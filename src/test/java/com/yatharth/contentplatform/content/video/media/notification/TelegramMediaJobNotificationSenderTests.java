package com.yatharth.contentplatform.content.video.media.notification;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobType;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class TelegramMediaJobNotificationSenderTests {

    @Test
    void completedMessageContainsJobAndOutputDetails() {
        TelegramMediaJobNotificationSender sender =
                new TelegramMediaJobNotificationSender(
                        properties(),
                        new ObjectMapper()
                );

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setId(9L);
        event.setMediaJobId(501L);
        event.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        event.setSourceContentId(86L);
        event.setCandidateKey("candidate-a");
        event.setFromStatus(MediaProcessingJobStatus.PROCESSING);
        event.setToStatus(MediaProcessingJobStatus.COMPLETED);
        event.setOutputFilePath("generated/videos/candidate.mp4");
        event.setDurationSeconds(91);

        String message = sender.formatMessage(event);

        assertThat(message).contains("Media job #501: COMPLETED");
        assertThat(message).contains("Source: 86");
        assertThat(message).contains("Candidate: candidate-a");
        assertThat(message).contains("PROCESSING -> COMPLETED");
        assertThat(message).contains("generated/videos/candidate.mp4");
        assertThat(message).contains("Duration: 91s");
        assertThat(message).contains("Event: 9");
    }

    @Test
    void testNotificationIsClearlyLabeled() {
        TelegramMediaJobNotificationSender sender =
                new TelegramMediaJobNotificationSender(
                        properties(),
                        new ObjectMapper()
                );

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setMediaJobId(28L);
        event.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        event.setFromStatus(MediaProcessingJobStatus.COMPLETED);
        event.setToStatus(MediaProcessingJobStatus.COMPLETED);

        assertThat(sender.formatMessage(event))
                .contains("Media notification test")
                .contains("job #28")
                .contains("COMPLETED");
    }

    @Test
    void failedMessageIncludesUsefulError() {
        TelegramMediaJobNotificationSender sender =
                new TelegramMediaJobNotificationSender(
                        properties(),
                        new ObjectMapper()
                );

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setMediaJobId(502L);
        event.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        event.setFromStatus(MediaProcessingJobStatus.PROCESSING);
        event.setToStatus(MediaProcessingJobStatus.FAILED);
        event.setErrorMessage("render request failed");

        assertThat(sender.formatMessage(event))
                .contains("FAILED")
                .contains("render request failed");
    }

    private MediaJobNotificationProperties properties() {
        return new MediaJobNotificationProperties(
                true,
                "telegram",
                2000,
                5,
                15,
                "token",
                "chat"
        );
    }
}
