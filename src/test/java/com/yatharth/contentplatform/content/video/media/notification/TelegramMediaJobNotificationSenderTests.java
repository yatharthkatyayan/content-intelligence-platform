package com.yatharth.contentplatform.content.video.media.notification;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobType;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class TelegramMediaJobNotificationSenderTests {

    @Test
    void completedMessageContainsJobAndOutputDetails() {
        TelegramMediaJobNotificationSender sender = sender();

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

        assertThat(message)
                .isEqualTo("✅ Short generated\n\n#501 • 91s");
    }

    @Test
    void testNotificationIsClearlyLabeled() {
        TelegramMediaJobNotificationSender sender = sender();

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setMediaJobId(28L);
        event.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        event.setFromStatus(MediaProcessingJobStatus.COMPLETED);
        event.setToStatus(MediaProcessingJobStatus.COMPLETED);

        assertThat(sender.formatMessage(event))
                .isEqualTo("🧪 Notification test\n\n#28 • completed");
    }

    @Test
    void taskCompletionShowsFriendlyNameAndElapsedTime() {
        TelegramMediaJobNotificationSender sender = sender();

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setNotificationKind(PlatformNotificationKind.TASK);
        event.setTaskType("ANIME_ANALYSIS_PROXY");
        event.setTaskStatus("COMPLETED");
        event.setMessage("episode.mkv");
        event.setElapsedSeconds(74.0);

        assertThat(sender.formatMessage(event))
                .isEqualTo(
                        "✅ Analysis proxy complete\n\n"
                                + "episode.mkv\n\n"
                                + "⏱ 1m 14s"
                );
    }

    @Test
    void observableGpuStartUsesFriendlyName() {
        TelegramMediaJobNotificationSender sender = sender();

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setNotificationKind(PlatformNotificationKind.TASK);
        event.setTaskType("gridshare.worker.benchmark-start");
        event.setTaskStatus("STARTED");

        assertThat(sender.formatMessage(event))
                .isEqualTo("⚙️ GPU preprocessing");
    }

    @Test
    void captionValidationWaitingUsesCompactStatusTitle() {
        TelegramMediaJobNotificationSender sender = sender();

        MediaJobNotificationEvent waiting = new MediaJobNotificationEvent();
        waiting.setNotificationKind(PlatformNotificationKind.TASK);
        waiting.setTaskType("ANIME_CAPTION_VALIDATION");
        waiting.setTaskStatus("WAITING");
        waiting.setMessage("Full-episode review required");

        assertThat(sender.formatMessage(waiting))
                .isEqualTo(
                        "🟠 Caption validation waiting\n\n"
                                + "Full-episode review required"
                );

        MediaJobNotificationEvent retry = new MediaJobNotificationEvent();
        retry.setNotificationKind(PlatformNotificationKind.TASK);
        retry.setTaskType("ANIME_AUDIO_PREPROCESSING");
        retry.setTaskStatus("RETRY");
        retry.setMessage("temporary worker outage");

        assertThat(sender.formatMessage(retry))
                .isEqualTo(
                        "🔁 Episode audio preprocessing retry\n\n"
                                + "temporary worker outage"
                );
    }

    @Test
    void approvalRequestUsesCompactAttentionFormat() {
        TelegramMediaJobNotificationSender sender = sender();

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setNotificationKind(
                PlatformNotificationKind.APPROVAL_REQUIRED
        );
        event.setTitle("🟠 Approval needed");
        event.setMessage("Review Gojo/Geto Short idea");

        assertThat(sender.formatMessage(event))
                .isEqualTo(
                        "🟠 Approval needed\n\n"
                                + "Review Gojo/Geto Short idea"
                );
    }

    @Test
    void taskNotificationCanUseExplicitTitle() {
        TelegramMediaJobNotificationSender sender = sender();

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setNotificationKind(PlatformNotificationKind.TASK);
        event.setTaskType("ANIME_CAPTION_VALIDATION");
        event.setTaskStatus("COMPLETED");
        event.setTitle("✅ S02E03 caption phase complete");
        event.setMessage("Pass 1 • words 0-199 verified");

        assertThat(sender.formatMessage(event))
                .isEqualTo(
                        "✅ S02E03 caption phase complete\n\n"
                                + "Pass 1 • words 0-199 verified"
                );
    }

    @Test
    void platformMessageUsesFourThousandVisibleCharacterBudget() {
        TelegramMediaJobNotificationSender sender = sender();

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setNotificationKind(PlatformNotificationKind.INFO);
        event.setTitle("ℹ️ Detailed processing report");
        event.setMessage("x".repeat(5000));
        event.setElapsedSeconds(75.0);

        String message = sender.formatMessage(event);

        assertThat(message)
                .hasSize(
                        TelegramMediaJobNotificationSender
                                .MAX_TELEGRAM_VISIBLE_TEXT_LENGTH
                )
                .startsWith("ℹ️ Detailed processing report\n\n")
                .endsWith("\n\n⏱ 1m 15s")
                .contains("...");
    }

    @Test
    void telegramHtmlBoldsTitleAndEscapesDynamicContent() {
        TelegramMediaJobNotificationSender sender = sender();

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setNotificationKind(
                PlatformNotificationKind.ACTION_REQUIRED
        );
        event.setTitle("🔔 Review <S02E03> & approve");
        event.setMessage(
                "Line one\n\nUse <b>literal</b> & \"quotes\"."
        );

        assertThat(sender.formatTelegramHtml(event))
                .isEqualTo(
                        "<b>🔔 Review &lt;S02E03&gt; &amp; approve</b>"
                                + "\n\n"
                                + "Line one\n\n"
                                + "Use &lt;b&gt;literal&lt;/b&gt; "
                                + "&amp; &quot;quotes&quot;."
                );
    }

    @Test
    void failedMessageCanCarryDetailedErrorWithinGlobalBudget() {
        TelegramMediaJobNotificationSender sender = sender();

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setMediaJobId(502L);
        event.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        event.setFromStatus(MediaProcessingJobStatus.PROCESSING);
        event.setToStatus(MediaProcessingJobStatus.FAILED);
        event.setErrorMessage("render request failed " + "detail ".repeat(800));

        String message = sender.formatMessage(event);

        assertThat(message)
                .startsWith("❌ Render failed\n\n#502\n\nrender request failed")
                .hasSizeLessThanOrEqualTo(
                        TelegramMediaJobNotificationSender
                                .MAX_TELEGRAM_VISIBLE_TEXT_LENGTH
                );
    }

    @Test
    void failedMessageIncludesUsefulError() {
        TelegramMediaJobNotificationSender sender = sender();

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setMediaJobId(502L);
        event.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        event.setFromStatus(MediaProcessingJobStatus.PROCESSING);
        event.setToStatus(MediaProcessingJobStatus.FAILED);
        event.setErrorMessage("render request failed");

        assertThat(sender.formatMessage(event))
                .isEqualTo("❌ Render failed\n\n#502\n\nrender request failed");
    }

    private TelegramMediaJobNotificationSender sender() {
        return new TelegramMediaJobNotificationSender(
                properties(),
                new ObjectMapper()
        );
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
