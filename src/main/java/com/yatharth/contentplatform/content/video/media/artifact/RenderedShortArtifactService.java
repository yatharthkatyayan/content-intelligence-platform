package com.yatharth.contentplatform.content.video.media.artifact;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobRepository;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobType;
import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationOutboxService;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationKind;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationRequest;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Duration;
import java.time.Instant;
import java.time.YearMonth;
import java.time.ZoneOffset;
import java.util.HexFormat;
import java.util.List;
import java.util.Locale;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class RenderedShortArtifactService {

    private static final int MAX_ERROR_LENGTH = 2000;
    static final long DEFAULT_R2_RETENTION_HOURS = 72L;
    static final long ABSOLUTE_MAX_R2_RETENTION_HOURS = 72L;

    private final RenderedShortArtifactRepository artifactRepository;
    private final MediaProcessingJobRepository mediaJobRepository;
    private final RenderedShortAccessProperties properties;
    private final List<RenderedShortStorage> storages;
    private final MediaJobNotificationOutboxService notificationOutboxService;

    public void queueForCompletedJob(MediaProcessingJob job) {
        if (job == null
                || job.getId() == null
                || !isReviewableJobType(job.getJobType())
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

    /**
     * Called after the media-job transaction has COMMITTED. A separate
     * transaction is required: otherwise JPA writes from an afterCommit
     * callback can reuse the completed transaction without another commit.
     */
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void queueForCommittedJob(MediaProcessingJob job) {
        queueForCompletedJob(job);
    }

    @Transactional
    public RenderedShortAccessResponse ensureGeneratedVideoAccess(
            String outputFileName,
            Integer durationSeconds
    ) {
        Path localFile = resolveLocalVideoPath(outputFileName);
        String normalizedOutputPath =
                "generated/videos/" + localFile.getFileName();

        MediaProcessingJob job = mediaJobRepository
                .findFirstByOutputFilePathAndJobTypeOrderByCreatedAtDesc(
                        normalizedOutputPath,
                        MediaProcessingJobType.REVIEW_ARTIFACT
                )
                .orElse(null);

        if (job == null) {
            Instant now = Instant.now();
            job = new MediaProcessingJob();
            job.setJobType(MediaProcessingJobType.REVIEW_ARTIFACT);
            job.setStatus(MediaProcessingJobStatus.COMPLETED);
            job.setRetryCount(0);
            job.setQueuedAt(now);
            job.setStartedAt(now);
            job.setCompletedAt(now);
            job.setOutputFilePath(normalizedOutputPath);
            job.setDurationSeconds(durationSeconds);
            job.setRenderRevision(sha256(localFile));
            job = mediaJobRepository.saveAndFlush(job);
        } else if (durationSeconds != null
                && !durationSeconds.equals(job.getDurationSeconds())) {
            job.setDurationSeconds(durationSeconds);
            job = mediaJobRepository.saveAndFlush(job);
        }

        queueForCompletedJob(job);
        return ensureAccess(job.getId());
    }

    @Transactional
    public RenderedShortAccessResponse ensureAccess(Long mediaJobId) {
        MediaProcessingJob job = requiredCompletedReviewableJob(mediaJobId);
        queueForCompletedJob(job);

        RenderedShortArtifact artifact =
                artifactRepository.findByMediaJobId(mediaJobId)
                        .orElseThrow(() ->
                                new IllegalStateException(
                                        "Rendered Short artifact was not queued"
                                )
                        );

        if (artifact.getStatus() == RenderedShortArtifactStatus.AVAILABLE
                && remoteRetentionExpired(artifact)) {
            expireRemoteCopy(artifact, job);
        }

        if (artifact.getStatus() == RenderedShortArtifactStatus.AVAILABLE) {
            Path localFile = resolveLocalVideo(job);
            if (!artifactMatchesLocalFile(artifact, localFile)) {
                requeueFromAuthoritativeLocalFile(artifact);
            }
        }

        if (artifact.getStatus() == RenderedShortArtifactStatus.LOCAL_ONLY) {
            // Local storage is authoritative. Re-upload only after confirming
            // the durable local rendered file still exists.
            resolveLocalVideo(job);
            requeueFromAuthoritativeLocalFile(artifact);
        }

        return response(artifact);
    }

    @Transactional(readOnly = true)
    public RenderedShortAccessResponse getAccess(Long mediaJobId) {
        requiredCompletedReviewableJob(mediaJobId);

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
                    requiredCompletedReviewableJob(artifact.getMediaJobId());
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
            artifact.setRemoteDeletedAt(null);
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
                                Map.of(
                                        "bucketUsageBytes",
                                        uploaded.bucketUsageBytesAfterUpload(),
                                        "hardLimitBytes",
                                        R2RenderedShortStorage.ABSOLUTE_HARD_LIMIT_BYTES
                                )
                        )
                );
            }

            try {
                Duration notificationLifetime = signedLifetimeFor(artifact);
                if (!notificationLifetime.isZero()
                        && !notificationLifetime.isNegative()) {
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
                                    "rendered-short-"
                                            + job.getId()
                                            + "-"
                                            + uploaded.artifactFingerprint(),
                                    "RENDERED_SHORT_ACCESS",
                                    "COMPLETED",
                                    "🎬 Short ready",
                                    summary,
                                    null,
                                    "▶️ Watch Short",
                                    watchUrl,
                                    Map.of(
                                            "mediaJobId", job.getId(),
                                            "artifactFingerprint",
                                            uploaded.artifactFingerprint()
                                    )
                            )
                    );
                }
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
                            Map.of(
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
                                Map.of(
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

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void cleanupNext() {
        if (!properties.enabled()) {
            return;
        }

        Instant cutoff = Instant.now().minus(
                Duration.ofHours(retentionHours())
        );

        RenderedShortArtifact artifact =
                artifactRepository.findNextForCleanup(cutoff).orElse(null);

        if (artifact == null) {
            return;
        }

        try {
            MediaProcessingJob job =
                    requiredCompletedReviewableJob(artifact.getMediaJobId());
            expireRemoteCopy(artifact, job);
        } catch (R2OperationLimitExceededException exception) {
            // The operation-budget service already emits the cost-safety
            // notification. Keep the remote copy until a later cleanup pass.
            artifact.setLastError(shorten(exception.getMessage()));
            artifactRepository.save(artifact);
        } catch (RuntimeException exception) {
            // Never delete the remote copy if the authoritative local file
            // cannot be verified. This preserves the only known copy instead
            // of turning a local-storage problem into data loss.
            artifact.setLastError(shorten(exception.getMessage()));
            artifactRepository.save(artifact);

            notificationOutboxService.recordPlatformEvent(
                    new PlatformNotificationRequest(
                            PlatformNotificationKind.ACTION_REQUIRED,
                            "content-api",
                            "r2-cleanup-" + artifact.getMediaJobId(),
                            "R2_TEMPORARY_CLEANUP",
                            "BLOCKED",
                            "⚠️ R2 cleanup blocked",
                            "#" + artifact.getMediaJobId()
                                    + " • local copy must be verified",
                            null,
                            null,
                            null,
                            Map.of(
                                    "mediaJobId", artifact.getMediaJobId(),
                                    "error", shorten(exception.getMessage())
                            )
                    )
            );
        }
    }

    private void expireRemoteCopy(
            RenderedShortArtifact artifact,
            MediaProcessingJob job
    ) {
        // This verification is deliberately before DeleteObject. R2 is only a
        // temporary access cache; local storage must remain authoritative.
        resolveLocalVideo(job);

        if (artifact.getBucket() == null
                || artifact.getBucket().isBlank()
                || artifact.getObjectKey() == null
                || artifact.getObjectKey().isBlank()) {
            throw new IllegalStateException(
                    "Available rendered Short has no remote object identity"
            );
        }

        storageFor(artifact.getProvider()).delete(
                artifact.getBucket(),
                artifact.getObjectKey()
        );

        artifact.setStatus(RenderedShortArtifactStatus.LOCAL_ONLY);
        artifact.setRemoteDeletedAt(Instant.now());
        artifact.setNextAttemptAt(null);
        artifact.setLastError(null);
        artifactRepository.save(artifact);
    }

    private RenderedShortAccessResponse response(
            RenderedShortArtifact artifact
    ) {
        String reviewUrl = null;
        Instant expiresAt = null;
        RenderedShortArtifactStatus responseStatus = artifact.getStatus();

        if (responseStatus == RenderedShortArtifactStatus.AVAILABLE
                && remoteRetentionExpired(artifact)) {
            responseStatus = RenderedShortArtifactStatus.LOCAL_ONLY;
        }

        if (responseStatus == RenderedShortArtifactStatus.AVAILABLE) {
            Duration lifetime = signedLifetimeFor(artifact);
            if (!lifetime.isZero() && !lifetime.isNegative()) {
                URI signed = storageFor(artifact.getProvider())
                        .presignGet(
                                artifact.getBucket(),
                                artifact.getObjectKey(),
                                lifetime
                        );
                reviewUrl = signed.toString();
                expiresAt = Instant.now().plus(lifetime);
            }
        }

        return new RenderedShortAccessResponse(
                artifact.getMediaJobId(),
                responseStatus,
                artifact.getProvider(),
                artifact.getObjectKey(),
                artifact.getSizeBytes(),
                artifact.getArtifactFingerprint(),
                reviewUrl,
                expiresAt,
                artifact.getLastError()
        );
    }

    private Duration signedLifetimeFor(
            RenderedShortArtifact artifact
    ) {
        long configuredMinutes = Math.max(
                1L,
                Math.min(properties.signedUrlMinutes(), 10080L)
        );

        if (artifact.getUploadedAt() == null) {
            return Duration.ofMinutes(configuredMinutes);
        }

        Instant remoteDeleteAt = artifact.getUploadedAt().plus(
                Duration.ofHours(retentionHours())
        );
        Duration remaining = Duration.between(
                Instant.now(),
                remoteDeleteAt
        );

        if (remaining.isZero() || remaining.isNegative()) {
            return Duration.ZERO;
        }

        Duration configured = Duration.ofMinutes(configuredMinutes);
        return remaining.compareTo(configured) < 0
                ? remaining
                : configured;
    }

    private boolean remoteRetentionExpired(
            RenderedShortArtifact artifact
    ) {
        if (artifact.getUploadedAt() == null) {
            return false;
        }

        Instant deleteAt = artifact.getUploadedAt().plus(
                Duration.ofHours(retentionHours())
        );
        return !Instant.now().isBefore(deleteAt);
    }

    static long boundedRetentionHours(long configured) {
        if (configured <= 0L) {
            return DEFAULT_R2_RETENTION_HOURS;
        }
        return Math.min(
                configured,
                ABSOLUTE_MAX_R2_RETENTION_HOURS
        );
    }

    private long retentionHours() {
        return boundedRetentionHours(properties.r2RetentionHours());
    }

    private boolean isReviewableJobType(MediaProcessingJobType jobType) {
        return jobType == MediaProcessingJobType.CREATIVE_RENDER
                || jobType == MediaProcessingJobType.REVIEW_ARTIFACT;
    }

    private MediaProcessingJob requiredCompletedReviewableJob(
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

        if (!isReviewableJobType(job.getJobType())) {
            throw new IllegalArgumentException(
                    "Rendered Short access is only supported for creative renders "
                            + "and explicit review artifacts"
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
        return resolveLocalVideoPath(job.getOutputFilePath());
    }

    private Path resolveLocalVideoPath(String outputPath) {
        if (outputPath == null || outputPath.isBlank()) {
            throw new IllegalArgumentException(
                    "Rendered review output file name is required"
            );
        }

        Path root = Path.of(
                defaultIfBlank(
                        properties.localVideoRoot(),
                        "/app/generated/videos"
                )
        ).toAbsolutePath().normalize();

        String normalized = outputPath.replace('\\', '/').trim();
        String fileName = Path.of(normalized).getFileName().toString();
        if (!fileName.toLowerCase(Locale.ROOT).endsWith(".mp4")) {
            throw new IllegalArgumentException(
                    "Rendered review output must be an MP4"
            );
        }

        Path resolved = root.resolve(fileName)
                .toAbsolutePath()
                .normalize();

        if (!resolved.startsWith(root)) {
            throw new IllegalArgumentException(
                    "Rendered review output escapes approved video root"
            );
        }
        if (!Files.isRegularFile(resolved)) {
            throw new IllegalStateException(
                    "Rendered Short file was not found: " + fileName
            );
        }

        return resolved;
    }

    private void requeueFromAuthoritativeLocalFile(
            RenderedShortArtifact artifact
    ) {
        artifact.setStatus(RenderedShortArtifactStatus.PENDING);
        artifact.setAttemptCount(0);
        artifact.setNextAttemptAt(null);
        artifact.setLastError(null);
        artifact.setUploadedAt(null);
        artifact.setSizeBytes(null);
        artifact.setArtifactFingerprint(null);
        artifactRepository.save(artifact);
    }

    private boolean artifactMatchesLocalFile(
            RenderedShortArtifact artifact,
            Path localFile
    ) {
        final long localSize;
        try {
            localSize = Files.size(localFile);
        } catch (IOException exception) {
            throw new IllegalStateException(
                    "Unable to read authoritative rendered Short size",
                    exception
            );
        }

        if (artifact.getSizeBytes() == null
                || artifact.getSizeBytes().longValue() != localSize) {
            return false;
        }

        String remoteFingerprint = artifact.getArtifactFingerprint();
        if (remoteFingerprint == null || remoteFingerprint.isBlank()) {
            return false;
        }

        return remoteFingerprint.equalsIgnoreCase(sha256(localFile));
    }

    private String sha256(Path path) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            try (InputStream input = Files.newInputStream(path)) {
                byte[] buffer = new byte[1024 * 1024];
                int read;
                while ((read = input.read(buffer)) >= 0) {
                    if (read > 0) {
                        digest.update(buffer, 0, read);
                    }
                }
            }
            return HexFormat.of().formatHex(digest.digest());
        } catch (NoSuchAlgorithmException | IOException exception) {
            throw new IllegalStateException(
                    "Failed to fingerprint authoritative rendered Short",
                    exception
            );
        }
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
