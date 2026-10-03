package com.yatharth.contentplatform.content.video.media.notification;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobType;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

class MediaJobNotificationDispatcherTests {

    @Test
    void successfulDeliveryMarksEventDelivered() {
        MediaJobNotificationEventRepository repository =
                mock(MediaJobNotificationEventRepository.class);
        MediaJobNotificationSender sender =
                mock(MediaJobNotificationSender.class);

        when(sender.provider()).thenReturn("telegram");

        MediaJobNotificationEvent event = event();
        when(repository.findNextForDelivery())
                .thenReturn(Optional.of(event));
        when(repository.save(any(MediaJobNotificationEvent.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        MediaJobNotificationDispatcher dispatcher =
                new MediaJobNotificationDispatcher(
                        repository,
                        properties(5),
                        List.of(sender)
                );

        dispatcher.dispatchNext();

        verify(sender).send(event);
        assertThat(event.getDeliveryStatus())
                .isEqualTo(MediaJobNotificationDeliveryStatus.DELIVERED);
        assertThat(event.getDeliveryAttemptCount()).isEqualTo(1);
        assertThat(event.getDeliveredAt()).isNotNull();
        assertThat(event.getNextAttemptAt()).isNull();
    }

    @Test
    void failedDeliverySchedulesRetry() {
        MediaJobNotificationEventRepository repository =
                mock(MediaJobNotificationEventRepository.class);
        MediaJobNotificationSender sender =
                mock(MediaJobNotificationSender.class);

        when(sender.provider()).thenReturn("telegram");
        doThrow(new IllegalStateException("temporary"))
                .when(sender).send(any());

        MediaJobNotificationEvent event = event();
        when(repository.findNextForDelivery())
                .thenReturn(Optional.of(event));

        MediaJobNotificationDispatcher dispatcher =
                new MediaJobNotificationDispatcher(
                        repository,
                        properties(5),
                        List.of(sender)
                );

        dispatcher.dispatchNext();

        assertThat(event.getDeliveryStatus())
                .isEqualTo(MediaJobNotificationDeliveryStatus.RETRY);
        assertThat(event.getDeliveryAttemptCount()).isEqualTo(1);
        assertThat(event.getNextAttemptAt()).isAfter(Instant.now());
        assertThat(event.getLastDeliveryError()).contains("temporary");
    }

    @Test
    void exhaustedDeliveryIsPersistedAsFailed() {
        MediaJobNotificationEventRepository repository =
                mock(MediaJobNotificationEventRepository.class);
        MediaJobNotificationSender sender =
                mock(MediaJobNotificationSender.class);

        when(sender.provider()).thenReturn("telegram");
        doThrow(new IllegalStateException("still broken"))
                .when(sender).send(any());

        MediaJobNotificationEvent event = event();
        event.setDeliveryAttemptCount(2);

        when(repository.findNextForDelivery())
                .thenReturn(Optional.of(event));

        MediaJobNotificationDispatcher dispatcher =
                new MediaJobNotificationDispatcher(
                        repository,
                        properties(3),
                        List.of(sender)
                );

        dispatcher.dispatchNext();

        assertThat(event.getDeliveryStatus())
                .isEqualTo(MediaJobNotificationDeliveryStatus.FAILED);
        assertThat(event.getDeliveryAttemptCount()).isEqualTo(3);
        assertThat(event.getNextAttemptAt()).isNull();
    }

    private MediaJobNotificationEvent event() {
        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setId(20L);
        event.setMediaJobId(501L);
        event.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        event.setSourceContentId(86L);
        event.setCandidateKey("candidate-a");
        event.setFromStatus(MediaProcessingJobStatus.PROCESSING);
        event.setToStatus(MediaProcessingJobStatus.COMPLETED);
        event.setJobRetryCount(0);
        event.setDeliveryStatus(MediaJobNotificationDeliveryStatus.PENDING);
        event.setDeliveryAttemptCount(0);
        return event;
    }

    private MediaJobNotificationProperties properties(int maxAttempts) {
        return new MediaJobNotificationProperties(
                true,
                "telegram",
                2000,
                maxAttempts,
                15,
                "token",
                "chat"
        );
    }
}
