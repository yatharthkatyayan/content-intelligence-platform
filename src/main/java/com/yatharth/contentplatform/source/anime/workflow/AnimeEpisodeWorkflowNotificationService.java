package com.yatharth.contentplatform.source.anime.workflow;

import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationOutboxService;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationKind;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationRequest;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.util.Map;

@Service
@RequiredArgsConstructor
public class AnimeEpisodeWorkflowNotificationService {

    private static final String SOURCE_SYSTEM = "anime-workflow";

    private final MediaJobNotificationOutboxService outboxService;

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void stageStarted(
            Long workflowId,
            Long sourceContentId,
            AnimeEpisodeWorkflowStage stage
    ) {
        record(
                taskId(workflowId, stage),
                taskType(stage),
                "STARTED",
                sourceContentId,
                stage,
                null
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void stageCompleted(
            Long workflowId,
            Long sourceContentId,
            AnimeEpisodeWorkflowStage stage
    ) {
        record(
                taskId(workflowId, stage),
                taskType(stage),
                "COMPLETED",
                sourceContentId,
                stage,
                null
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void waitingForTranscriptVerification(
            Long workflowId,
            Long sourceContentId
    ) {
        record(
                taskId(
                        workflowId,
                        AnimeEpisodeWorkflowStage.TRANSCRIPT_VERIFICATION
                ),
                "ANIME_TRANSCRIPT_VERIFICATION",
                "WAITING",
                sourceContentId,
                AnimeEpisodeWorkflowStage.TRANSCRIPT_VERIFICATION,
                "Full-episode transcript verification is required before preprocessing can continue."
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void waitingForEpisodeIntelligence(
            Long workflowId,
            Long sourceContentId
    ) {
        record(
                taskId(
                        workflowId,
                        AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE
                ),
                "ANIME_EPISODE_INTELLIGENCE",
                "WAITING",
                sourceContentId,
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE,
                "Episode Intelligence is ready for the external editorial handoff."
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void preprocessingReady(
            Long workflowId,
            Long sourceContentId
    ) {
        record(
                "anime-workflow-" + workflowId + "-preprocessing",
                "ANIME_EPISODE_PREPROCESSING",
                "COMPLETED",
                sourceContentId,
                AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED,
                "Episode preprocessing is READY."
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void retryScheduled(
            Long workflowId,
            Long sourceContentId,
            AnimeEpisodeWorkflowStage stage,
            int retryCount,
            String errorMessage
    ) {
        record(
                taskId(workflowId, stage) + "-retry-" + retryCount,
                taskType(stage),
                "RETRY",
                sourceContentId,
                stage,
                errorMessage
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void recoveredAfterRestart(
            Long workflowId,
            Long sourceContentId,
            AnimeEpisodeWorkflowStage stage
    ) {
        record(
                taskId(workflowId, stage) + "-recovery",
                taskType(stage),
                "RETRY",
                sourceContentId,
                stage,
                "Interrupted work was recovered after application restart and will resume from the persisted stage."
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void stageFailed(
            Long workflowId,
            Long sourceContentId,
            AnimeEpisodeWorkflowStage stage,
            String errorMessage
    ) {
        record(
                taskId(workflowId, stage),
                taskType(stage),
                "FAILED",
                sourceContentId,
                stage,
                errorMessage
        );
    }

    private void record(
            String taskId,
            String taskType,
            String taskStatus,
            Long sourceContentId,
            AnimeEpisodeWorkflowStage stage,
            String message
    ) {
        outboxService.recordPlatformEvent(
                new PlatformNotificationRequest(
                        PlatformNotificationKind.TASK,
                        SOURCE_SYSTEM,
                        taskId,
                        taskType,
                        taskStatus,
                        null,
                        message,
                        null,
                        null,
                        null,
                        Map.of(
                                "sourceContentId", sourceContentId,
                                "stage", stage.name()
                        )
                )
        );
    }

    private String taskId(
            Long workflowId,
            AnimeEpisodeWorkflowStage stage
    ) {
        return "anime-workflow-"
                + workflowId
                + "-"
                + stage.name().toLowerCase();
    }

    private String taskType(AnimeEpisodeWorkflowStage stage) {
        return switch (stage) {
            case AUDIO_PREPROCESSING -> "ANIME_AUDIO_PREPROCESSING";
            case TRANSCRIPT_VERIFICATION -> "ANIME_TRANSCRIPT_VERIFICATION";
            case VIDEO_PREPROCESSING -> "ANIME_VIDEO_PREPROCESSING";
            case EPISODE_INTELLIGENCE -> "ANIME_EPISODE_INTELLIGENCE";
            case PREPROCESSING_COMPLETED -> "ANIME_EPISODE_PREPROCESSING";
            case MOMENT_HOOK_PLANNING -> "ANIME_MOMENT_HOOK_PLANNING";
            case MEDIA_RENDERING -> "ANIME_MEDIA_RENDERING";
            case COMPLETED -> "ANIME_EPISODE_WORKFLOW";
        };
    }
}
