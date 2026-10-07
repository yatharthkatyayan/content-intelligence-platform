package com.yatharth.contentplatform.content.video.media.notification;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobType;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

class MediaJobNotificationOutboxServiceTests {

    @Test
    void recordsEnabledStatusTransitionWithJobSnapshot() {
        MediaJobNotificationEventRepository repository =
                mock(MediaJobNotificationEventRepository.class);
        MediaJobNotificationProperties properties =
                properties(true);

        when(repository.save(any(MediaJobNotificationEvent.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        MediaJobNotificationOutboxService service =
                new MediaJobNotificationOutboxService(
                        repository,
                        properties,
                        new ObjectMapper()
                );

        MediaProcessingJob job = job();
        job.setStatus(MediaProcessingJobStatus.COMPLETED);
        job.setOutputFilePath("generated/videos/test.mp4");
        job.setDurationSeconds(88);

        service.recordStatusTransition(
                job,
                MediaProcessingJobStatus.PROCESSING
        );

        var captor = org.mockito.ArgumentCaptor.forClass(
                MediaJobNotificationEvent.class
        );
        verify(repository).save(captor.capture());

        MediaJobNotificationEvent event = captor.getValue();
        assertThat(event.getMediaJobId()).isEqualTo(501L);
        assertThat(event.getJobType())
                .isEqualTo(MediaProcessingJobType.CREATIVE_RENDER);
        assertThat(event.getSourceContentId()).isEqualTo(86L);
        assertThat(event.getCandidateKey()).isEqualTo("candidate-a");
        assertThat(event.getFromStatus())
                .isEqualTo(MediaProcessingJobStatus.PROCESSING);
        assertThat(event.getToStatus())
                .isEqualTo(MediaProcessingJobStatus.COMPLETED);
        assertThat(event.getOutputFilePath())
                .isEqualTo("generated/videos/test.mp4");
        assertThat(event.getDurationSeconds()).isEqualTo(88);
        assertThat(event.getDeliveryStatus())
                .isEqualTo(MediaJobNotificationDeliveryStatus.PENDING);
    }

    @Test
    void testNotificationUsesCurrentJobStatusWithoutChangingJob() {
        MediaJobNotificationEventRepository repository =
                mock(MediaJobNotificationEventRepository.class);

        when(repository.save(any(MediaJobNotificationEvent.class)))
                .thenAnswer(invocation -> {
                    MediaJobNotificationEvent event = invocation.getArgument(0);
                    event.setId(77L);
                    return event;
                });

        MediaJobNotificationOutboxService service =
                new MediaJobNotificationOutboxService(
                        repository,
                        properties(true),
                        new ObjectMapper()
                );

        MediaProcessingJob job = job();
        job.setStatus(MediaProcessingJobStatus.COMPLETED);

        MediaJobNotificationEvent event =
                service.recordTestNotification(job);

        assertThat(job.getStatus())
                .isEqualTo(MediaProcessingJobStatus.COMPLETED);
        assertThat(event.getId()).isEqualTo(77L);
        assertThat(event.getFromStatus())
                .isEqualTo(MediaProcessingJobStatus.COMPLETED);
        assertThat(event.getToStatus())
                .isEqualTo(MediaProcessingJobStatus.COMPLETED);
        assertThat(event.getDeliveryStatus())
                .isEqualTo(MediaJobNotificationDeliveryStatus.PENDING);
    }

    @Test
    void recordsIdempotentGenericTaskEvent() {
        MediaJobNotificationEventRepository repository =
                mock(MediaJobNotificationEventRepository.class);

        when(repository.findFirstBySourceSystemAndTaskIdAndTaskStatus(
                "media-worker",
                "task-123",
                "COMPLETED"
        )).thenReturn(java.util.Optional.empty());

        when(repository.save(any(MediaJobNotificationEvent.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        MediaJobNotificationOutboxService service =
                new MediaJobNotificationOutboxService(
                        repository,
                        properties(true),
                        new ObjectMapper()
                );

        MediaJobNotificationEvent event =
                service.recordPlatformEvent(
                        new PlatformNotificationRequest(
                                PlatformNotificationKind.TASK,
                                "media-worker",
                                "task-123",
                                "ANIME_ANALYSIS_PROXY",
                                "completed",
                                null,
                                "episode.mkv",
                                12.5,
                                null,
                                null,
                                java.util.Map.of("sizeBytes", 1234)
                        )
                );

        assertThat(event.getNotificationKind())
                .isEqualTo(PlatformNotificationKind.TASK);
        assertThat(event.getTaskStatus()).isEqualTo("COMPLETED");
        assertThat(event.getElapsedSeconds()).isEqualTo(12.5);
        assertThat(event.getMetadataJson())
                .contains("\"sizeBytes\":1234");
        assertThat(event.getDeliveryStatus())
                .isEqualTo(MediaJobNotificationDeliveryStatus.PENDING);
    }

    @Test
    void skipsEventWhenNotificationsAreDisabled() {
        MediaJobNotificationEventRepository repository =
                mock(MediaJobNotificationEventRepository.class);

        MediaJobNotificationOutboxService service =
                new MediaJobNotificationOutboxService(
                        repository,
                        properties(false),
                        new ObjectMapper()
                );

        MediaProcessingJob job = job();
        job.setStatus(MediaProcessingJobStatus.QUEUED);

        service.recordStatusTransition(job, null);

        verifyNoInteractions(repository);
    }

    @Test
    void skipsEventWhenStatusDidNotChange() {
        MediaJobNotificationEventRepository repository =
                mock(MediaJobNotificationEventRepository.class);

        MediaJobNotificationOutboxService service =
                new MediaJobNotificationOutboxService(
                        repository,
                        properties(true),
                        new ObjectMapper()
                );

        MediaProcessingJob job = job();
        job.setStatus(MediaProcessingJobStatus.QUEUED);

        service.recordStatusTransition(
                job,
                MediaProcessingJobStatus.QUEUED
        );

        verifyNoInteractions(repository);
    }

    @Test
    void reportsNotificationDeliveryHealthWithoutExposingCredentials() {
        MediaJobNotificationEventRepository repository =
                mock(MediaJobNotificationEventRepository.class);

        MediaJobNotificationEvent oldest = new MediaJobNotificationEvent();
        oldest.setId(397L);
        oldest.setDeliveryStatus(
                MediaJobNotificationDeliveryStatus.PENDING
        );
        oldest.setCreatedAt(
                java.time.Instant.parse("2026-10-07T00:00:00Z")
        );

        MediaJobNotificationEvent problem = new MediaJobNotificationEvent();
        problem.setId(398L);
        problem.setDeliveryStatus(
                MediaJobNotificationDeliveryStatus.RETRY
        );
        problem.setDeliveryAttemptCount(2);
        problem.setLastDeliveryError("Telegram HTTP 429");

        when(repository.countByDeliveryStatus(
                MediaJobNotificationDeliveryStatus.PENDING
        )).thenReturn(3L);
        when(repository.countByDeliveryStatus(
                MediaJobNotificationDeliveryStatus.RETRY
        )).thenReturn(1L);
        when(repository.countByDeliveryStatus(
                MediaJobNotificationDeliveryStatus.FAILED
        )).thenReturn(2L);
        when(repository.countByDeliveryStatus(
                MediaJobNotificationDeliveryStatus.DELIVERED
        )).thenReturn(40L);
        when(repository.findFirstByDeliveryStatusInOrderByCreatedAtAsc(
                any()
        )).thenReturn(java.util.Optional.of(oldest));
        when(repository.findFirstByDeliveryStatusInOrderByUpdatedAtDesc(
                any()
        )).thenReturn(java.util.Optional.of(problem));

        MediaJobNotificationOutboxService service =
                new MediaJobNotificationOutboxService(
                        repository,
                        properties(true),
                        new ObjectMapper()
                );

        PlatformNotificationStatusResponse status = service.status();

        assertThat(status.enabled()).isTrue();
        assertThat(status.telegramBotTokenConfigured()).isTrue();
        assertThat(status.telegramChatIdConfigured()).isTrue();
        assertThat(status.pendingCount()).isEqualTo(3L);
        assertThat(status.retryCount()).isEqualTo(1L);
        assertThat(status.failedCount()).isEqualTo(2L);
        assertThat(status.deliveredCount()).isEqualTo(40L);
        assertThat(status.oldestUndeliveredEventId()).isEqualTo(397L);
        assertThat(status.latestProblemEventId()).isEqualTo(398L);
        assertThat(status.latestProblemStatus()).isEqualTo("RETRY");
        assertThat(status.latestProblemAttemptCount()).isEqualTo(2);
        assertThat(status.latestProblemError()).contains("429");
    }

    @Test
    void reportsOneNotificationEventDeliveryState() {
        MediaJobNotificationEventRepository repository =
                mock(MediaJobNotificationEventRepository.class);
        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setId(397L);
        event.setNotificationKind(PlatformNotificationKind.INFO);
        event.setSourceSystem("chatgpt-control-agent");
        event.setTitle("Runtime test");
        event.setDeliveryStatus(
                MediaJobNotificationDeliveryStatus.DELIVERED
        );
        event.setDeliveryAttemptCount(1);
        event.setDeliveredAt(
                java.time.Instant.parse("2026-10-07T00:05:00Z")
        );

        when(repository.findById(397L))
                .thenReturn(java.util.Optional.of(event));

        MediaJobNotificationOutboxService service =
                new MediaJobNotificationOutboxService(
                        repository,
                        properties(true),
                        new ObjectMapper()
                );

        PlatformNotificationEventStatusResponse status =
                service.eventStatus(397L);

        assertThat(status.eventId()).isEqualTo(397L);
        assertThat(status.deliveryStatus()).isEqualTo("DELIVERED");
        assertThat(status.deliveryAttemptCount()).isEqualTo(1);
        assertThat(status.deliveredAt()).isNotNull();
    }

    private MediaProcessingJob job() {
        MediaProcessingJob job = new MediaProcessingJob();
        job.setId(501L);
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setSourceContentId(86L);
        job.setCandidateKey("candidate-a");
        job.setRetryCount(0);
        return job;
    }

    private MediaJobNotificationProperties properties(boolean enabled) {
        return new MediaJobNotificationProperties(
                enabled,
                "telegram",
                2000,
                5,
                15,
                "token",
                "chat"
        );
    }
}
