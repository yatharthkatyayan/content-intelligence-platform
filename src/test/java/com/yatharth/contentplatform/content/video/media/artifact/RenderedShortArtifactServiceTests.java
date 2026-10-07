package com.yatharth.contentplatform.content.video.media.artifact;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobRepository;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobType;
import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationOutboxService;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationKind;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationRequest;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

class RenderedShortArtifactServiceTests {

    @TempDir
    Path tempDir;

    @Test
    void completedCreativeJobQueuesPrivateArtifact() {
        RenderedShortArtifactRepository artifactRepository =
                mock(RenderedShortArtifactRepository.class);
        MediaProcessingJobRepository mediaJobRepository =
                mock(MediaProcessingJobRepository.class);

        when(artifactRepository.findByMediaJobId(28L))
                .thenReturn(Optional.empty());

        RenderedShortArtifactService service =
                new RenderedShortArtifactService(
                        artifactRepository,
                        mediaJobRepository,
                        properties(false),
                        List.of(mockStorage()),
                        mock(MediaJobNotificationOutboxService.class)
                );

        service.queueForCompletedJob(completedJob());

        var captor = org.mockito.ArgumentCaptor.forClass(
                RenderedShortArtifact.class
        );
        verify(artifactRepository).save(captor.capture());

        RenderedShortArtifact artifact = captor.getValue();
        assertThat(artifact.getMediaJobId()).isEqualTo(28L);
        assertThat(artifact.getProvider()).isEqualTo("r2");
        assertThat(artifact.getStatus())
                .isEqualTo(RenderedShortArtifactStatus.PENDING);
    }

    @Test
    void generatedVideoCanRegisterAsReviewArtifactWithoutProductionIdentity()
            throws Exception {
        Path videoRoot = Files.createDirectories(tempDir.resolve("videos"));
        Files.write(
                videoRoot.resolve("phase5d.mp4"),
                new byte[]{1, 2, 3, 4}
        );

        RenderedShortArtifactRepository artifactRepository =
                mock(RenderedShortArtifactRepository.class);
        MediaProcessingJobRepository mediaJobRepository =
                mock(MediaProcessingJobRepository.class);

        MediaProcessingJob[] savedJob = new MediaProcessingJob[1];
        when(mediaJobRepository
                .findFirstByOutputFilePathAndJobTypeOrderByCreatedAtDesc(
                        "generated/videos/phase5d.mp4",
                        MediaProcessingJobType.REVIEW_ARTIFACT
                ))
                .thenReturn(Optional.empty());
        when(mediaJobRepository.saveAndFlush(any(MediaProcessingJob.class)))
                .thenAnswer(invocation -> {
                    MediaProcessingJob job = invocation.getArgument(0);
                    job.setId(42L);
                    savedJob[0] = job;
                    return job;
                });
        when(mediaJobRepository.findById(42L))
                .thenAnswer(invocation -> Optional.of(savedJob[0]));

        RenderedShortArtifact artifact = new RenderedShortArtifact();
        artifact.setMediaJobId(42L);
        artifact.setProvider("r2");
        artifact.setStatus(RenderedShortArtifactStatus.PENDING);
        artifact.setAttemptCount(0);

        when(artifactRepository.findByMediaJobId(42L))
                .thenReturn(
                        Optional.empty(),
                        Optional.of(artifact),
                        Optional.of(artifact)
                );

        RenderedShortArtifactService service =
                new RenderedShortArtifactService(
                        artifactRepository,
                        mediaJobRepository,
                        properties(true),
                        List.of(mockStorage()),
                        mock(MediaJobNotificationOutboxService.class)
                );

        RenderedShortAccessResponse response =
                service.ensureGeneratedVideoAccess("phase5d.mp4", 34);

        assertThat(response.mediaJobId()).isEqualTo(42L);
        assertThat(response.status())
                .isEqualTo(RenderedShortArtifactStatus.PENDING);
        assertThat(savedJob[0].getJobType())
                .isEqualTo(MediaProcessingJobType.REVIEW_ARTIFACT);
        assertThat(savedJob[0].getStatus())
                .isEqualTo(MediaProcessingJobStatus.COMPLETED);
        assertThat(savedJob[0].getOutputFilePath())
                .isEqualTo("generated/videos/phase5d.mp4");
        assertThat(savedJob[0].getDurationSeconds()).isEqualTo(34);
        assertThat(savedJob[0].getRenderRevision()).hasSize(64);
    }

    @Test
    void syncUploadsPendingArtifactAndMarksAvailable() throws Exception {
        Path videoRoot = Files.createDirectories(
                tempDir.resolve("videos")
        );
        Path video = videoRoot.resolve("short.mp4");
        Files.write(video, new byte[]{1, 2, 3, 4});

        RenderedShortArtifactRepository artifactRepository =
                mock(RenderedShortArtifactRepository.class);
        MediaProcessingJobRepository mediaJobRepository =
                mock(MediaProcessingJobRepository.class);
        RenderedShortStorage storage = mockStorage();
        MediaJobNotificationOutboxService notificationOutbox =
                mock(MediaJobNotificationOutboxService.class);

        MediaProcessingJob job = completedJob();
        job.setOutputFilePath("generated/videos/short.mp4");

        RenderedShortArtifact artifact = new RenderedShortArtifact();
        artifact.setId(7L);
        artifact.setMediaJobId(28L);
        artifact.setProvider("r2");
        artifact.setStatus(RenderedShortArtifactStatus.PENDING);
        artifact.setAttemptCount(0);

        when(artifactRepository.findNextForSync())
                .thenReturn(Optional.of(artifact));
        when(mediaJobRepository.findById(28L))
                .thenReturn(Optional.of(job));
        when(storage.upload(eq(28L), eq(video)))
                .thenReturn(
                        new RenderedShortUploadResult(
                                "rendered-shorts/media-job-28/short.mp4",
                                "content-platform-shorts",
                                4L,
                                "abc123",
                                4L,
                                false
                        )
                );
        when(storage.presignGet(
                eq("content-platform-shorts"),
                eq("rendered-shorts/media-job-28/short.mp4"),
                any(Duration.class)
        )).thenReturn(
                URI.create("https://example.test/watch-short")
        );

        RenderedShortArtifactService service =
                new RenderedShortArtifactService(
                        artifactRepository,
                        mediaJobRepository,
                        properties(true),
                        List.of(storage),
                        notificationOutbox
                );

        service.syncNext();

        assertThat(artifact.getStatus())
                .isEqualTo(RenderedShortArtifactStatus.AVAILABLE);
        assertThat(artifact.getObjectKey())
                .isEqualTo("rendered-shorts/media-job-28/short.mp4");
        assertThat(artifact.getBucket())
                .isEqualTo("content-platform-shorts");
        assertThat(artifact.getSizeBytes()).isEqualTo(4L);
        assertThat(artifact.getArtifactFingerprint())
                .isEqualTo("abc123");
        assertThat(artifact.getUploadedAt()).isNotNull();
        assertThat(artifact.getRemoteDeletedAt()).isNull();
        assertThat(artifact.getLastError()).isNull();

        var notificationCaptor =
                org.mockito.ArgumentCaptor.forClass(
                        PlatformNotificationRequest.class
                );
        verify(notificationOutbox).recordPlatformEvent(
                notificationCaptor.capture()
        );
        PlatformNotificationRequest notification =
                notificationCaptor.getValue();
        assertThat(notification.notificationKind())
                .isEqualTo(PlatformNotificationKind.ARTIFACT_READY);
        assertThat(notification.taskId())
                .isEqualTo("rendered-short-28-abc123");
        assertThat(notification.actionLabel())
                .isEqualTo("▶️ Watch Short");
        assertThat(notification.actionUrl())
                .isEqualTo("https://example.test/watch-short");
    }

    @Test
    void storageLimitFailureStopsImmediatelyAndNotifiesUser() throws Exception {
        Path videoRoot = Files.createDirectories(
                tempDir.resolve("videos")
        );
        Path video = videoRoot.resolve("short.mp4");
        Files.write(video, new byte[]{1, 2, 3, 4});

        RenderedShortArtifactRepository artifactRepository =
                mock(RenderedShortArtifactRepository.class);
        MediaProcessingJobRepository mediaJobRepository =
                mock(MediaProcessingJobRepository.class);
        RenderedShortStorage storage = mockStorage();
        MediaJobNotificationOutboxService notificationOutbox =
                mock(MediaJobNotificationOutboxService.class);

        MediaProcessingJob job = completedJob();
        job.setOutputFilePath("generated/videos/short.mp4");

        RenderedShortArtifact artifact = new RenderedShortArtifact();
        artifact.setId(7L);
        artifact.setMediaJobId(28L);
        artifact.setProvider("r2");
        artifact.setStatus(RenderedShortArtifactStatus.PENDING);
        artifact.setAttemptCount(0);

        when(artifactRepository.findNextForSync())
                .thenReturn(Optional.of(artifact));
        when(mediaJobRepository.findById(28L))
                .thenReturn(Optional.of(job));
        when(storage.upload(eq(28L), eq(video)))
                .thenThrow(
                        new R2StorageLimitExceededException(
                                8_900_000_000L,
                                200_000_000L,
                                9_100_000_000L,
                                9_000_000_000L
                        )
                );

        RenderedShortArtifactService service =
                new RenderedShortArtifactService(
                        artifactRepository,
                        mediaJobRepository,
                        properties(true),
                        List.of(storage),
                        notificationOutbox
                );

        service.syncNext();

        assertThat(artifact.getStatus())
                .isEqualTo(RenderedShortArtifactStatus.FAILED);
        assertThat(artifact.getNextAttemptAt()).isNull();

        var notificationCaptor =
                org.mockito.ArgumentCaptor.forClass(
                        PlatformNotificationRequest.class
                );
        verify(notificationOutbox).recordPlatformEvent(
                notificationCaptor.capture()
        );

        PlatformNotificationRequest notification =
                notificationCaptor.getValue();
        assertThat(notification.notificationKind())
                .isEqualTo(PlatformNotificationKind.ACTION_REQUIRED);
        assertThat(notification.title())
                .isEqualTo("🛑 R2 upload blocked");
        assertThat(notification.message())
                .contains("9.10 GB projected")
                .contains("9 GB safety cap");
    }

    @Test
    void availableArtifactReturnsExpiringSignedUrl() {
        RenderedShortArtifactRepository artifactRepository =
                mock(RenderedShortArtifactRepository.class);
        MediaProcessingJobRepository mediaJobRepository =
                mock(MediaProcessingJobRepository.class);
        RenderedShortStorage storage = mockStorage();

        MediaProcessingJob job = completedJob();
        RenderedShortArtifact artifact = new RenderedShortArtifact();
        artifact.setMediaJobId(28L);
        artifact.setProvider("r2");
        artifact.setStatus(RenderedShortArtifactStatus.AVAILABLE);
        artifact.setBucket("content-platform-shorts");
        artifact.setObjectKey(
                "rendered-shorts/media-job-28/short.mp4"
        );
        artifact.setSizeBytes(1234L);
        artifact.setArtifactFingerprint("abc123");
        artifact.setUploadedAt(Instant.now());

        when(mediaJobRepository.findById(28L))
                .thenReturn(Optional.of(job));
        when(artifactRepository.findByMediaJobId(28L))
                .thenReturn(Optional.of(artifact));
        when(storage.presignGet(
                eq("content-platform-shorts"),
                eq("rendered-shorts/media-job-28/short.mp4"),
                any(Duration.class)
        )).thenReturn(
                URI.create("https://example.test/private-short")
        );

        RenderedShortArtifactService service =
                new RenderedShortArtifactService(
                        artifactRepository,
                        mediaJobRepository,
                        properties(true),
                        List.of(storage),
                        mock(MediaJobNotificationOutboxService.class)
                );

        RenderedShortAccessResponse response =
                service.getAccess(28L);

        assertThat(response.status())
                .isEqualTo(RenderedShortArtifactStatus.AVAILABLE);
        assertThat(response.reviewUrl())
                .isEqualTo("https://example.test/private-short");
        assertThat(response.reviewUrlExpiresAt()).isNotNull();
    }

    @Test
    void cleanupDeletesExpiredRemoteCopyOnlyAfterLocalFileIsVerified()
            throws Exception {
        Path videoRoot = Files.createDirectories(
                tempDir.resolve("videos")
        );
        Files.write(
                videoRoot.resolve("short.mp4"),
                new byte[]{1, 2, 3, 4}
        );

        RenderedShortArtifactRepository artifactRepository =
                mock(RenderedShortArtifactRepository.class);
        MediaProcessingJobRepository mediaJobRepository =
                mock(MediaProcessingJobRepository.class);
        RenderedShortStorage storage = mockStorage();

        MediaProcessingJob job = completedJob();
        job.setOutputFilePath("generated/videos/short.mp4");

        RenderedShortArtifact artifact = availableArtifact();
        artifact.setUploadedAt(Instant.now().minus(Duration.ofHours(80)));

        when(artifactRepository.findNextForCleanup(any(Instant.class)))
                .thenReturn(Optional.of(artifact));
        when(mediaJobRepository.findById(28L))
                .thenReturn(Optional.of(job));

        RenderedShortArtifactService service =
                new RenderedShortArtifactService(
                        artifactRepository,
                        mediaJobRepository,
                        properties(true),
                        List.of(storage),
                        mock(MediaJobNotificationOutboxService.class)
                );

        service.cleanupNext();

        verify(storage).delete(
                "content-platform-shorts",
                "rendered-shorts/media-job-28/short.mp4"
        );
        assertThat(artifact.getStatus())
                .isEqualTo(RenderedShortArtifactStatus.LOCAL_ONLY);
        assertThat(artifact.getRemoteDeletedAt()).isNotNull();
        assertThat(artifact.getLastError()).isNull();
    }

    @Test
    void cleanupRetainsRemoteCopyWhenAuthoritativeLocalFileIsMissing() {
        RenderedShortArtifactRepository artifactRepository =
                mock(RenderedShortArtifactRepository.class);
        MediaProcessingJobRepository mediaJobRepository =
                mock(MediaProcessingJobRepository.class);
        RenderedShortStorage storage = mockStorage();
        MediaJobNotificationOutboxService notifications =
                mock(MediaJobNotificationOutboxService.class);

        MediaProcessingJob job = completedJob();
        job.setOutputFilePath("generated/videos/missing.mp4");

        RenderedShortArtifact artifact = availableArtifact();
        artifact.setUploadedAt(Instant.now().minus(Duration.ofHours(80)));

        when(artifactRepository.findNextForCleanup(any(Instant.class)))
                .thenReturn(Optional.of(artifact));
        when(mediaJobRepository.findById(28L))
                .thenReturn(Optional.of(job));

        RenderedShortArtifactService service =
                new RenderedShortArtifactService(
                        artifactRepository,
                        mediaJobRepository,
                        properties(true),
                        List.of(storage),
                        notifications
                );

        service.cleanupNext();

        verify(storage, never()).delete(anyString(), anyString());
        assertThat(artifact.getStatus())
                .isEqualTo(RenderedShortArtifactStatus.AVAILABLE);
        assertThat(artifact.getLastError())
                .contains("was not found");

        var captor = org.mockito.ArgumentCaptor.forClass(
                PlatformNotificationRequest.class
        );
        verify(notifications).recordPlatformEvent(captor.capture());
        assertThat(captor.getValue().notificationKind())
                .isEqualTo(PlatformNotificationKind.ACTION_REQUIRED);
        assertThat(captor.getValue().title())
                .isEqualTo("⚠️ R2 cleanup blocked");
    }

    @Test
    void localOnlyArtifactCanBeRequeuedFromAuthoritativeLocalFile()
            throws Exception {
        Path videoRoot = Files.createDirectories(
                tempDir.resolve("videos")
        );
        Files.write(
                videoRoot.resolve("short.mp4"),
                new byte[]{1, 2, 3, 4}
        );

        RenderedShortArtifactRepository artifactRepository =
                mock(RenderedShortArtifactRepository.class);
        MediaProcessingJobRepository mediaJobRepository =
                mock(MediaProcessingJobRepository.class);
        RenderedShortStorage storage = mockStorage();

        MediaProcessingJob job = completedJob();
        job.setOutputFilePath("generated/videos/short.mp4");

        RenderedShortArtifact artifact = availableArtifact();
        artifact.setStatus(RenderedShortArtifactStatus.LOCAL_ONLY);
        artifact.setRemoteDeletedAt(Instant.now());

        when(mediaJobRepository.findById(28L))
                .thenReturn(Optional.of(job));
        when(artifactRepository.findByMediaJobId(28L))
                .thenReturn(Optional.of(artifact));

        RenderedShortArtifactService service =
                new RenderedShortArtifactService(
                        artifactRepository,
                        mediaJobRepository,
                        properties(true),
                        List.of(storage),
                        mock(MediaJobNotificationOutboxService.class)
                );

        RenderedShortAccessResponse response = service.ensureAccess(28L);

        assertThat(response.status())
                .isEqualTo(RenderedShortArtifactStatus.PENDING);
        assertThat(artifact.getStatus())
                .isEqualTo(RenderedShortArtifactStatus.PENDING);
        assertThat(artifact.getAttemptCount()).isZero();
        assertThat(artifact.getUploadedAt()).isNull();
        assertThat(response.reviewUrl()).isNull();
    }

    @Test
    void availableArtifactWithStaleFingerprintIsRequeuedFromLocalMaster()
            throws Exception {
        Path videoRoot = Files.createDirectories(
                tempDir.resolve("videos")
        );
        Files.write(
                videoRoot.resolve("short.mp4"),
                new byte[]{1, 2, 3, 4}
        );

        RenderedShortArtifactRepository artifactRepository =
                mock(RenderedShortArtifactRepository.class);
        MediaProcessingJobRepository mediaJobRepository =
                mock(MediaProcessingJobRepository.class);
        RenderedShortStorage storage = mockStorage();

        MediaProcessingJob job = completedJob();
        job.setOutputFilePath("generated/videos/short.mp4");

        RenderedShortArtifact artifact = availableArtifact();
        artifact.setSizeBytes(4L);
        artifact.setArtifactFingerprint("stale-fingerprint");
        artifact.setUploadedAt(Instant.now());

        when(mediaJobRepository.findById(28L))
                .thenReturn(Optional.of(job));
        when(artifactRepository.findByMediaJobId(28L))
                .thenReturn(Optional.of(artifact));

        RenderedShortArtifactService service =
                new RenderedShortArtifactService(
                        artifactRepository,
                        mediaJobRepository,
                        properties(true),
                        List.of(storage),
                        mock(MediaJobNotificationOutboxService.class)
                );

        RenderedShortAccessResponse response = service.ensureAccess(28L);

        assertThat(response.status())
                .isEqualTo(RenderedShortArtifactStatus.PENDING);
        assertThat(artifact.getStatus())
                .isEqualTo(RenderedShortArtifactStatus.PENDING);
        assertThat(artifact.getSizeBytes()).isNull();
        assertThat(artifact.getArtifactFingerprint()).isNull();
        assertThat(artifact.getUploadedAt()).isNull();
        assertThat(response.reviewUrl()).isNull();
        verify(storage, never()).presignGet(
                anyString(),
                anyString(),
                any(Duration.class)
        );
    }

    @Test
    void matchingAvailableArtifactRemainsAvailableOnEnsureAccess()
            throws Exception {
        Path videoRoot = Files.createDirectories(
                tempDir.resolve("videos")
        );
        Files.write(
                videoRoot.resolve("short.mp4"),
                new byte[]{1, 2, 3, 4}
        );

        RenderedShortArtifactRepository artifactRepository =
                mock(RenderedShortArtifactRepository.class);
        MediaProcessingJobRepository mediaJobRepository =
                mock(MediaProcessingJobRepository.class);
        RenderedShortStorage storage = mockStorage();

        MediaProcessingJob job = completedJob();
        job.setOutputFilePath("generated/videos/short.mp4");

        RenderedShortArtifact artifact = availableArtifact();
        artifact.setSizeBytes(4L);
        artifact.setArtifactFingerprint(
                "9f64a747e1b97f131fabb6b447296c9b6f0201e79fb3c5356e6c77e89b6a806a"
        );
        artifact.setUploadedAt(Instant.now());

        when(mediaJobRepository.findById(28L))
                .thenReturn(Optional.of(job));
        when(artifactRepository.findByMediaJobId(28L))
                .thenReturn(Optional.of(artifact));
        when(storage.presignGet(
                eq("content-platform-shorts"),
                eq("rendered-shorts/media-job-28/short.mp4"),
                any(Duration.class)
        )).thenReturn(
                URI.create("https://example.test/current-short")
        );

        RenderedShortArtifactService service =
                new RenderedShortArtifactService(
                        artifactRepository,
                        mediaJobRepository,
                        properties(true),
                        List.of(storage),
                        mock(MediaJobNotificationOutboxService.class)
                );

        RenderedShortAccessResponse response = service.ensureAccess(28L);

        assertThat(response.status())
                .isEqualTo(RenderedShortArtifactStatus.AVAILABLE);
        assertThat(response.artifactFingerprint())
                .isEqualTo(
                        "9f64a747e1b97f131fabb6b447296c9b6f0201e79fb3c5356e6c77e89b6a806a"
                );
        assertThat(response.reviewUrl())
                .isEqualTo("https://example.test/current-short");
        verify(artifactRepository, never()).save(artifact);
    }

    @Test
    void configurationCanNeverKeepR2CopyBeyondSeventyTwoHours() {
        assertThat(
                RenderedShortArtifactService.boundedRetentionHours(48L)
        ).isEqualTo(48L);

        assertThat(
                RenderedShortArtifactService.boundedRetentionHours(72L)
        ).isEqualTo(72L);

        assertThat(
                RenderedShortArtifactService.boundedRetentionHours(168L)
        ).isEqualTo(72L);
    }

    private RenderedShortArtifact availableArtifact() {
        RenderedShortArtifact artifact = new RenderedShortArtifact();
        artifact.setId(7L);
        artifact.setMediaJobId(28L);
        artifact.setProvider("r2");
        artifact.setStatus(RenderedShortArtifactStatus.AVAILABLE);
        artifact.setBucket("content-platform-shorts");
        artifact.setObjectKey(
                "rendered-shorts/media-job-28/short.mp4"
        );
        artifact.setSizeBytes(1234L);
        artifact.setArtifactFingerprint("abc123");
        artifact.setAttemptCount(0);
        return artifact;
    }

    private MediaProcessingJob completedJob() {
        MediaProcessingJob job = new MediaProcessingJob();
        job.setId(28L);
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setStatus(MediaProcessingJobStatus.COMPLETED);
        job.setOutputFilePath("generated/videos/short.mp4");
        job.setDurationSeconds(82);
        job.setRetryCount(0);
        return job;
    }

    private RenderedShortStorage mockStorage() {
        RenderedShortStorage storage = mock(RenderedShortStorage.class);
        when(storage.provider()).thenReturn("r2");
        return storage;
    }

    private RenderedShortAccessProperties properties(boolean enabled) {
        return new RenderedShortAccessProperties(
                enabled,
                "r2",
                tempDir.resolve("videos").toString(),
                3000,
                5,
                30,
                15,
                900000,
                72,
                "account",
                "content-platform-shorts",
                "access",
                "secret",
                8_000_000_000L,
                9_000_000_000L,
                800_000L,
                900_000L,
                8_000_000L,
                9_000_000L,
                100L
        );
    }
}
