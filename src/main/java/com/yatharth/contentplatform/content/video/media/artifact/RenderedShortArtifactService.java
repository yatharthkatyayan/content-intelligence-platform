package com.yatharth.contentplatform.content.video.media.artifact;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobRepository;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobType;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationOutboxService;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationKind;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationRequest;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.time.YearMonth;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Locale;

@Service
@RequiredArgsConstructor
public class RenderedShortArtifactService {

    private static final int MAX_ERROR_LENGTH = 2000;

    private final RenderedShortArtifactRepository artifactRepository;
    private final MediaProcessingJobRepository mediaJobRepository;
    private final RenderedShortAccessProperties properties;
    private final List<RenderedShortStorage> storages;
    private final MediaJobNotificationOutboxService notificationOutboxService;

    public void queueForCompletedJob(MediaProcessingJob job) {
        if (job == null
                || job.getId() == null
                || job.getJobType() != MediaProcessingJobType.CREATIVE_RENDER
                || job.getStatus() != MediaProcessingJobStatus.COMPLETED
                || job.getOutputFilePath() == null
                || job.getOutputFilePath().isBlank()) {
            return;
        }

        if (artifactRepository.findByMediaJobId(job.getId()).isPresent()) {
            return;
        }

        RenderedShortArtifact artifact = new RenderedShortArtifact();
        artifact.setMediaJobId(job.getId());
        artifact.setProvider(normalizedProvider());
        artifact.setStatus(RenderedShortArtifactStatus.PENDING);
        artifact.setAttemptCount(0);
        artifactRepository.save(artifact);
    }

    @Transactional
    public RenderedShortAccessResponse ensureAccess(Long mediaJobId) {
        MediaProcessingJob job = requiredCompletedCreativeJob(mediaJobId);
        queueForCompletedJob(job);

        RenderedShortArtifact artifact =
                artifactRepository.findByMediaJobId(mediaJobId)
                        .orElseThrow(() ->
                                new IllegalStateException(
                                        "Rendered Short artifact was not queued"
                                )
                        );

        return response(artifact);
    }

    @Transactional(readOnly = true)
    public RenderedShortAccessResponse getAccess(Long mediaJobId) {
        requiredCompletedCreativeJob(mediaJobId);

        RenderedShortArtifact artifact =
                artifactRepository.findByMediaJobId(mediaJobId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Rendered Short access is not queued for media job: "
                                                + mediaJobId
                                )
                        );

        return response(artifact);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void syncNext() {
        if (!properties.enabled()) {
            return;
        }

        RenderedShortArtifact artifact =
                artifactRepository.findNextForSync().orElse(null);

        if (artifact == null) {
            return;
        }

        int attempt = (
                artifact.getAttemptCount() == null
                        ? 0
                        : artifact.getAttemptCount()
        ) + 1;
        artifact.setAttemptCount(attempt);

        try {
            MediaProcessingJob job =
                    requiredCompletedCreativeJob(artifact.getMediaJobId());
            Path localFile = resolveLocalVideo(job);
            RenderedShortStorage storage =
                    storageFor(artifact.getProvider());

            RenderedShortUploadResult uploaded =
                    storage.upload(job.getId(), localFile);

            artifact.setObjectKey(uploaded.objectKey());
            artifact.setBucket(uploaded.bucket());
            artifact.setSizeBytes(uploaded.sizeBytes());
            artifact.setArtifactFingerprint(
                    uploaded.artifactFingerprint()
            );
            artifact.setStatus(RenderedShortArtifactStatus.AVAILABLE);
            artifact.setUploadedAt(Instant.now());
            artifact.setNextAttemptAt(null);
            artifact.setLastError(null);
            artifactRepository.save(artifact);

            if (uploaded.storageWarning()) {
                String monthKey = YearMonth.now(ZoneOffset.UTC).toString();
                notificationOutboxService.recordPlatformEvent(
                        new PlatformNotificationRequest(
                                PlatformNotificationKind.ACTION_REQUIRED,
                                "content-api",
                                "r2-storage-warning-" + monthKey,
                                "R2_STORAGE_GUARD",
                                "WARNING",
                                "⚠️ R2 storage warning",
                                formatStorage(uploaded.bucketUsageBytesAfterUpload())
                                        + " used • 9 GB safety cap",
                                null,
                                null,
                                null,
                                java.util.Map.of(
                                        "bucketUsageBytes",
                                        uploaded.bucketUsageBytesAfterUpload(),
                                        "hardLimitBytes",
                                        R2RenderedShortStorage.ABSOLUTE_HARD_LIMIT_BYTES
                                )
                        )
                );
            }

            try {
                Duration notificationLifetime = Duration.ofMinutes(
                        Math.max(
                                1L,
                                Math.min(properties.signedUrlMinutes(), 10080L)
                        )
                );
                String watchUrl = storage.presignGet(
                        uploaded.bucket(),
                        uploaded.objectKey(),
                        notificationLifetime
                ).toString();

                String summary = "#" + job.getId();
                if (job.getDurationSeconds() != null) {
                    summary += " • " + job.getDurationSeconds() + "s";
                }

                notificationOutboxService.recordPlatformEvent(
                        new PlatformNotificationRequest(
                                PlatformNotificationKind.ARTIFACT_READY,
                                "content-api",
                                "rendered-short-" + job.getId(),
                                "RENDERED_SHORT_ACCESS",
                                "COMPLETED",
                                "🎬 Short ready",
                                summary,
                                null,
                                "▶️ Watch Short",
                                watchUrl,
                                java.util.Map.of(
                                        "mediaJobId", job.getId(),
                                        "artifactFingerprint",
                                        uploaded.artifactFingerprint()
                                )
                        )
                );
            } catch (R2OperationLimitExceededException exception) {
                artifact.setLastError(shorten(exception.getMessage()));
                artifactRepository.save(artifact);
            }
        } catch (R2OperationLimitExceededException exception) {
            artifact.setStatus(RenderedShortArtifactStatus.FAILED);
            artifact.setNextAttemptAt(null);
            artifact.setLastError(shorten(exception.getMessage()));
            artifactRepository.save(artifact);
        } catch (R2StorageLimitExceededException exception) {
            artifact.setStatus(RenderedShortArtifactStatus.FAILED);
            artifact.setNextAttemptAt(null);
            artifact.setLastError(shorten(exception.getMessage()));
            artifactRepository.save(artifact);

            String monthKey = YearMonth.now(ZoneOffset.UTC).toString();
            notificationOutboxService.recordPlatformEvent(
                    new PlatformNotificationRequest(
                            PlatformNotificationKind.ACTION_REQUIRED,
                            "content-api",
                            "r2-storage-blocked-" + monthKey,
                            "R2_STORAGE_GUARD",
                            "BLOCKED",
                            "🛑 R2 upload blocked",
                            formatStorage(exception.getProjectedUsageBytes())
                                    + " projected • 9 GB safety cap",
                            null,
                            null,
                            null,
                            java.util.Map.of(
                                    "currentUsageBytes",
                                    exception.getCurrentUsageBytes(),
                                    "incomingBytes",
                                    exception.getIncomingBytes(),
                                    "projectedUsageBytes",
                                    exception.getProjectedUsageBytes(),
                                    "hardLimitBytes",
                                    exception.getHardLimitBytes()
                            )
                    )
            );
        } catch (RuntimeException exception) {
            int maxAttempts = Math.max(1, properties.maxAttempts());
            artifact.setLastError(shorten(exception.getMessage()));

            if (attempt >= maxAttempts) {
                artifact.setStatus(RenderedShortArtifactStatus.FAILED);
                artifact.setNextAttemptAt(null);

                notificationOutboxService.recordPlatformEvent(
                        new PlatformNotificationRequest(
                                PlatformNotificationKind.ACTION_REQUIRED,
                                "content-api",
                                "rendered-short-" + artifact.getMediaJobId(),
                                "RENDERED_SHORT_ACCESS",
                                "FAILED",
                                "⚠️ Short upload failed",
                                "#" + artifact.getMediaJobId(),
                                null,
                                null,
                                null,
                                java.util.Map.of(
                                        "mediaJobId", artifact.getMediaJobId()
                                )
                        )
                );
            } else {
                artifact.setStatus(RenderedShortArtifactStatus.RETRY);
                long baseDelay = Math.max(
                        1L,
                        properties.baseDelaySeconds()
                );
                long delaySeconds = baseDelay
                        * (1L << Math.min(attempt - 1, 10));
                artifact.setNextAttemptAt(
                        Instant.now().plusSeconds(delaySeconds)
                );
            }

            artifactRepository.save(artifact);
        }
    }

    private RenderedShortAccessResponse response(
            RenderedShortArtifact artifact
    ) {
        String reviewUrl = null;
        Instant expiresAt = null;

        if (artifact.getStatus() == RenderedShortArtifactStatus.AVAILABLE) {
            long minutes = Math.max(
                    1L,
                    Math.min(properties.signedUrlMinutes(), 10080L)
            );
            Duration lifetime = Duration.ofMinutes(minutes);
            URI signed = storageFor(artifact.getProvider())
                    .presignGet(
                            artifact.getBucket(),
                            artifact.getObjectKey(),
                            lifetime
                    );
            reviewUrl = signed.toString();
            expiresAt = Instant.now().plus(lifetime);
        }

        return new RenderedShortAccessResponse(
                artifact.getMediaJobId(),
                artifact.getStatus(),
                artifact.getProvider(),
                artifact.getObjectKey(),
                artifact.getSizeBytes(),
                artifact.getArtifactFingerprint(),
                reviewUrl,
                expiresAt,
                artifact.getLastError()
        );
    }

    private MediaProcessingJob requiredCompletedCreativeJob(
            Long mediaJobId
    ) {
        MediaProcessingJob job =
                mediaJobRepository.findById(mediaJobId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Media processing job not found: "
                                                + mediaJobId
                                )
                        );

        if (job.getJobType() != MediaProcessingJobType.CREATIVE_RENDER) {
            throw new IllegalArgumentException(
                    "Rendered Short access is only supported for creative renders"
            );
        }
        if (job.getStatus() != MediaProcessingJobStatus.COMPLETED) {
            throw new IllegalStateException(
                    "Rendered Short access requires a COMPLETED media job"
            );
        }
        if (job.getOutputFilePath() == null
                || job.getOutputFilePath().isBlank()) {
            throw new IllegalStateException(
                    "Completed media job has no output file"
            );
        }

        return job;
    }

    private Path resolveLocalVideo(MediaProcessingJob job) {
        Path root = Path.of(
                defaultIfBlank(
                        properties.localVideoRoot(),
                        "/app/generated/videos"
                )
        ).toAbsolutePath().normalize();

        String outputPath = job.getOutputFilePath()
                .replace('\\', '/')
                .trim();

        String fileName = Path.of(outputPath).getFileName().toString();
        if (!fileName.toLowerCase(Locale.ROOT).endsWith(".mp4")) {
            throw new IllegalStateException(
                    "Rendered Short output is not an MP4"
            );
        }

        Path resolved = root.resolve(fileName)
                .toAbsolutePath()
                .normalize();

        if (!resolved.startsWith(root)) {
            throw new IllegalStateException(
                    "Rendered Short output escapes approved video root"
            );
        }
        if (!Files.isRegularFile(resolved)) {
            throw new IllegalStateException(
                    "Rendered Short file was not found: " + fileName
            );
        }

        return resolved;
    }

    private RenderedShortStorage storageFor(String provider) {
        String normalized = (
                provider == null || provider.isBlank()
                        ? normalizedProvider()
                        : provider.trim().toLowerCase(Locale.ROOT)
        );

        return storages.stream()
                .filter(storage ->
                        storage.provider().equalsIgnoreCase(normalized)
                )
                .findFirst()
                .orElseThrow(() ->
                        new IllegalStateException(
                                "Unsupported rendered Short storage provider: "
                                        + normalized
                        )
                );
    }

    private String normalizedProvider() {
        return defaultIfBlank(
                properties.provider(),
                "r2"
        ).trim().toLowerCase(Locale.ROOT);
    }

    private String defaultIfBlank(String value, String fallback) {
        return value == null || value.isBlank() ? fallback : value;
    }

    private String formatStorage(long bytes) {
        return String.format(
                Locale.ROOT,
                "%.2f GB",
                bytes / 1_000_000_000.0
        );
    }

    private String shorten(String value) {
        if (value == null) {
            return null;
        }
        if (value.length() <= MAX_ERROR_LENGTH) {
            return value;
        }
        return value.substring(0, MAX_ERROR_LENGTH);
    }
}
