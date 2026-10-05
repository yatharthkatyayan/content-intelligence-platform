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
    void queuedUsesOneEpisodeLevelTaskIdentity() {
        MediaJobNotificationOutboxService outbox =
                mock(MediaJobNotificationOutboxService.class);
        AnimeEpisodeWorkflowNotificationService service =
                new AnimeEpisodeWorkflowNotificationService(outbox);

        service.queued(8L, 93L);

        PlatformNotificationRequest request = captured(outbox);

        assertThat(request.notificationKind())
                .isEqualTo(PlatformNotificationKind.TASK);
        assertThat(request.sourceSystem()).isEqualTo("anime-workflow");
        assertThat(request.taskId()).isEqualTo("anime-workflow-8");
        assertThat(request.taskType())
                .isEqualTo("ANIME_EPISODE_PREPROCESSING");
        assertThat(request.taskStatus()).isEqualTo("QUEUED");
        assertThat(request.metadata())
                .containsEntry("sourceContentId", 93L);
    }

    @Test
    void batchQueueUsesOneCoalescedNotification() {
        MediaJobNotificationOutboxService outbox =
                mock(MediaJobNotificationOutboxService.class);
        AnimeEpisodeWorkflowNotificationService service =
                new AnimeEpisodeWorkflowNotificationService(outbox);

        service.batchQueued(java.util.List.of(86L, 87L, 88L), 3L);

        PlatformNotificationRequest request = captured(outbox);

        assertThat(request.taskId())
                .startsWith("anime-preprocess-batch-");
        assertThat(request.taskType())
                .isEqualTo("ANIME_EPISODE_PREPROCESSING_BATCH");
        assertThat(request.taskStatus()).isEqualTo("QUEUED");
        assertThat(request.message())
                .isEqualTo("3 episodes queued for background preprocessing.");
        assertThat(request.metadata())
                .containsEntry("requestedEpisodeCount", 3)
                .containsEntry("queuedEpisodeCount", 3L);
    }

    @Test
    void captionValidationWaitingIsMeaningfulEpisodeHandoff() {
        MediaJobNotificationOutboxService outbox =
                mock(MediaJobNotificationOutboxService.class);
        AnimeEpisodeWorkflowNotificationService service =
                new AnimeEpisodeWorkflowNotificationService(outbox);

        service.captionValidationRequired(12L, 95L);

        PlatformNotificationRequest request = captured(outbox);

        assertThat(request.taskId()).isEqualTo("anime-workflow-12");
        assertThat(request.taskType()).isEqualTo("ANIME_CAPTION_VALIDATION");
        assertThat(request.taskStatus()).isEqualTo("WAITING");
        assertThat(request.message())
                .contains("Analysis proxy, audio and video preprocessing are complete")
                .contains("Caption validation");
    }

    @Test
    void completedUsesEpisodeLevelCompletionInsteadOfStageSpam() {
        MediaJobNotificationOutboxService outbox =
                mock(MediaJobNotificationOutboxService.class);
        AnimeEpisodeWorkflowNotificationService service =
                new AnimeEpisodeWorkflowNotificationService(outbox);

        service.preprocessingReady(9L, 94L);

        PlatformNotificationRequest request = captured(outbox);

        assertThat(request.taskId()).isEqualTo("anime-workflow-9");
        assertThat(request.taskType())
                .isEqualTo("ANIME_EPISODE_PREPROCESSING");
        assertThat(request.taskStatus()).isEqualTo("COMPLETED");
        assertThat(request.message()).contains("preprocessing is complete");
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
