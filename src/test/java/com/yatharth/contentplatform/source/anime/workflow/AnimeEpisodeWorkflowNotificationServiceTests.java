package com.yatharth.contentplatform.source.anime.workflow;

import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationOutboxService;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationKind;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationRequest;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;

class AnimeEpisodeWorkflowNotificationServiceTests {

    @Test
    void preprocessingStageStartUsesDurablePlatformOutbox() {
        MediaJobNotificationOutboxService outbox =
                mock(MediaJobNotificationOutboxService.class);
        AnimeEpisodeWorkflowNotificationService service =
                new AnimeEpisodeWorkflowNotificationService(outbox);

        service.stageStarted(
                8L,
                93L,
                AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING
        );

        PlatformNotificationRequest request = captured(outbox);

        assertThat(request.notificationKind())
                .isEqualTo(PlatformNotificationKind.TASK);
        assertThat(request.sourceSystem()).isEqualTo("anime-workflow");
        assertThat(request.taskId())
                .isEqualTo("anime-workflow-8-audio_preprocessing");
        assertThat(request.taskType())
                .isEqualTo("ANIME_AUDIO_PREPROCESSING");
        assertThat(request.taskStatus()).isEqualTo("STARTED");
        assertThat(request.metadata())
                .containsEntry("sourceContentId", 93L)
                .containsEntry("stage", "AUDIO_PREPROCESSING");
    }

    @Test
    void waitingForTranscriptVerificationIsMeaningfulAndNotQueuedNoise() {
        MediaJobNotificationOutboxService outbox =
                mock(MediaJobNotificationOutboxService.class);
        AnimeEpisodeWorkflowNotificationService service =
                new AnimeEpisodeWorkflowNotificationService(outbox);

        service.waitingForTranscriptVerification(12L, 95L);

        PlatformNotificationRequest request = captured(outbox);

        assertThat(request.taskStatus()).isEqualTo("WAITING");
        assertThat(request.taskType())
                .isEqualTo("ANIME_TRANSCRIPT_VERIFICATION");
        assertThat(request.message())
                .contains("Full-episode transcript verification");
    }

    @Test
    void retryHasUniqueAttemptIdentityAndFailureContext() {
        MediaJobNotificationOutboxService outbox =
                mock(MediaJobNotificationOutboxService.class);
        AnimeEpisodeWorkflowNotificationService service =
                new AnimeEpisodeWorkflowNotificationService(outbox);

        service.retryScheduled(
                9L,
                94L,
                AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING,
                2,
                "temporary media-worker outage"
        );

        PlatformNotificationRequest request = captured(outbox);

        assertThat(request.taskId())
                .isEqualTo("anime-workflow-9-video_preprocessing-retry-2");
        assertThat(request.taskStatus()).isEqualTo("RETRY");
        assertThat(request.message())
                .isEqualTo("temporary media-worker outage");
    }

    private PlatformNotificationRequest captured(
            MediaJobNotificationOutboxService outbox
    ) {
        ArgumentCaptor<PlatformNotificationRequest> captor =
                ArgumentCaptor.forClass(PlatformNotificationRequest.class);
        verify(outbox).recordPlatformEvent(captor.capture());
        return captor.getValue();
    }
}
