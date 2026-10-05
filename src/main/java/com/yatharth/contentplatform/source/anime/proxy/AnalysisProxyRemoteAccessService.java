package com.yatharth.contentplatform.source.anime.proxy;

import com.yatharth.contentplatform.content.video.media.artifact.R2RenderedShortStorage;
import com.yatharth.contentplatform.content.video.media.artifact.RenderedShortAccessProperties;
import com.yatharth.contentplatform.content.video.media.artifact.RenderedShortUploadResult;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflow;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;

@Service
@RequiredArgsConstructor
public class AnalysisProxyRemoteAccessService {
    public static final long DEFAULT_RETENTION_HOURS = 96L;
    public static final long MAX_RETENTION_HOURS = 96L;

    private final AnalysisProxyRemoteArtifactRepository repository;
    private final AnimeEpisodeWorkflowRepository workflowRepository;
    private final R2RenderedShortStorage storage;
    private final RenderedShortAccessProperties properties;

    @Transactional
    public AnalysisProxyRemoteAccessResponse ensure(Long sourceContentId) {
        AnimeEpisodeWorkflow workflow = requiredWorkflow(sourceContentId);
        Path local = resolveLocalProxy(workflow);

        AnalysisProxyRemoteArtifact artifact = repository.findBySourceContentId(sourceContentId)
                .orElseGet(() -> {
                    AnalysisProxyRemoteArtifact value = new AnalysisProxyRemoteArtifact();
                    value.setSourceContentId(sourceContentId);
                    value.setProvider("r2");
                    return value;
                });

        if (artifact.getStatus() == AnalysisProxyRemoteArtifactStatus.AVAILABLE
                && artifact.getExpiresAt() != null
                && Instant.now().isBefore(artifact.getExpiresAt())) {
            return response(artifact);
        }

        try {
            RenderedShortUploadResult uploaded = storage.uploadAnalysisProxy(sourceContentId, local);
            Instant now = Instant.now();
            artifact.setStatus(AnalysisProxyRemoteArtifactStatus.AVAILABLE);
            artifact.setObjectKey(uploaded.objectKey());
            artifact.setBucket(uploaded.bucket());
            artifact.setSizeBytes(uploaded.sizeBytes());
            artifact.setArtifactFingerprint(uploaded.artifactFingerprint());
            artifact.setUploadedAt(now);
            artifact.setExpiresAt(now.plus(Duration.ofHours(retentionHours())));
            artifact.setRemoteDeletedAt(null);
            artifact.setLastError(null);
            repository.save(artifact);
            return response(artifact);
        } catch (RuntimeException exception) {
            artifact.setStatus(AnalysisProxyRemoteArtifactStatus.FAILED);
            artifact.setLastError(rootCauseMessage(exception));
            repository.save(artifact);
            return response(artifact);
        }
    }

    @Transactional(readOnly = true)
    public AnalysisProxyRemoteAccessResponse get(Long sourceContentId) {
        requiredWorkflow(sourceContentId);
        AnalysisProxyRemoteArtifact artifact = repository.findBySourceContentId(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException("Analysis proxy remote access not found: " + sourceContentId));
        return response(artifact);
    }

    @Transactional
    public AnalysisProxyRemoteAccessResponse delete(Long sourceContentId) {
        AnimeEpisodeWorkflow workflow = requiredWorkflow(sourceContentId);
        Path local = resolveLocalProxy(workflow);
        if (!Files.isRegularFile(local)) {
            throw new IllegalStateException("Local analysis proxy must exist before remote deletion");
        }

        AnalysisProxyRemoteArtifact artifact = repository.findBySourceContentId(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException("Analysis proxy remote access not found: " + sourceContentId));
        if (artifact.getStatus() == AnalysisProxyRemoteArtifactStatus.AVAILABLE) {
            storage.delete(artifact.getBucket(), artifact.getObjectKey());
            artifact.setStatus(AnalysisProxyRemoteArtifactStatus.LOCAL_ONLY);
            artifact.setRemoteDeletedAt(Instant.now());
            artifact.setLastError(null);
            repository.save(artifact);
        }
        return response(artifact);
    }

    @Transactional
    public void cleanupExpired() {
        repository.findFirstByStatusAndExpiresAtLessThanEqualOrderByExpiresAtAsc(
                AnalysisProxyRemoteArtifactStatus.AVAILABLE, Instant.now()
        ).ifPresent(artifact -> delete(artifact.getSourceContentId()));
    }

    private AnalysisProxyRemoteAccessResponse response(AnalysisProxyRemoteArtifact artifact) {
        String url = null;
        Instant urlExpires = null;
        if (artifact.getStatus() == AnalysisProxyRemoteArtifactStatus.AVAILABLE
                && artifact.getExpiresAt() != null
                && Instant.now().isBefore(artifact.getExpiresAt())) {
            long configuredMinutes = Math.max(1L, Math.min(properties.signedUrlMinutes(), 10080L));
            Duration remaining = Duration.between(Instant.now(), artifact.getExpiresAt());
            Duration lifetime = remaining.compareTo(Duration.ofMinutes(configuredMinutes)) < 0
                    ? remaining : Duration.ofMinutes(configuredMinutes);
            url = storage.presignGet(artifact.getBucket(), artifact.getObjectKey(), lifetime).toString();
            urlExpires = Instant.now().plus(lifetime);
        }
        return new AnalysisProxyRemoteAccessResponse(
                artifact.getSourceContentId(), artifact.getStatus(), artifact.getObjectKey(),
                artifact.getSizeBytes(), artifact.getArtifactFingerprint(), url, urlExpires,
                artifact.getExpiresAt(), artifact.getLastError());
    }

    private AnimeEpisodeWorkflow requiredWorkflow(Long sourceContentId) {
        return workflowRepository.findBySourceContentId(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException("Anime workflow not found: " + sourceContentId));
    }

    private Path resolveLocalProxy(AnimeEpisodeWorkflow workflow) {
        String fileName = workflow.getAnalysisProxyFileName();
        if (workflow.getAnalysisProxyCompletedAt() == null || fileName == null || fileName.isBlank()) {
            throw new IllegalStateException("Analysis proxy is not ready for source content: " + workflow.getSourceContent().getId());
        }
        Path root = Path.of("/app/analysis-proxy").toAbsolutePath().normalize();
        Path path = root.resolve(Path.of(fileName).getFileName()).toAbsolutePath().normalize();
        if (!path.startsWith(root) || !Files.isRegularFile(path)) {
            throw new IllegalStateException("Local analysis proxy file was not found: " + fileName);
        }
        return path;
    }

    private String rootCauseMessage(Throwable throwable) {
        Throwable current = throwable;
        while (current.getCause() != null && current.getCause() != current) {
            current = current.getCause();
        }
        String message = current.getMessage();
        String value = current.getClass().getSimpleName()
                + (message == null || message.isBlank() ? "" : ": " + message.trim());
        return value.length() <= 4000 ? value : value.substring(0, 4000);
    }

    static long boundedRetentionHours(long configured) {
        if (configured <= 0) return DEFAULT_RETENTION_HOURS;
        return Math.min(configured, MAX_RETENTION_HOURS);
    }

    private long retentionHours() {
        String raw = System.getenv("ANALYSIS_PROXY_R2_RETENTION_HOURS");
        if (raw == null || raw.isBlank()) return DEFAULT_RETENTION_HOURS;
        try { return boundedRetentionHours(Long.parseLong(raw.trim())); }
        catch (NumberFormatException ignored) { return DEFAULT_RETENTION_HOURS; }
    }
}
