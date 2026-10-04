package com.yatharth.contentplatform.content.video.media.notification;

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
                        properties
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
                        properties(true)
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
    void skipsEventWhenNotificationsAreDisabled() {
        MediaJobNotificationEventRepository repository =
                mock(MediaJobNotificationEventRepository.class);

        MediaJobNotificationOutboxService service =
                new MediaJobNotificationOutboxService(
                        repository,
                        properties(false)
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
                        properties(true)
                );

        MediaProcessingJob job = job();
        job.setStatus(MediaProcessingJobStatus.QUEUED);

        service.recordStatusTransition(
                job,
                MediaProcessingJobStatus.QUEUED
        );

        verifyNoInteractions(repository);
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
