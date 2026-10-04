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
