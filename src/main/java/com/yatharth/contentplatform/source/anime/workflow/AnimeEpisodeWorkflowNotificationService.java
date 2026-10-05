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
    private static final String TASK_TYPE = "ANIME_EPISODE_PREPROCESSING";

    private final MediaJobNotificationOutboxService outboxService;

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void queued(Long workflowId, Long sourceContentId) {
        record(
                workflowId,
                TASK_TYPE,
                "QUEUED",
                sourceContentId,
                "Episode preprocessing queued."
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void batchQueued(
            java.util.List<Long> sourceContentIds,
            long queuedCount
    ) {
        java.util.List<Long> ids = sourceContentIds == null
                ? java.util.List.of()
                : java.util.List.copyOf(sourceContentIds);
        String batchKey = Integer.toHexString(ids.hashCode());

        outboxService.recordPlatformEvent(
                new PlatformNotificationRequest(
                        PlatformNotificationKind.TASK,
                        SOURCE_SYSTEM,
                        "anime-preprocess-batch-" + batchKey,
                        "ANIME_EPISODE_PREPROCESSING_BATCH",
                        "QUEUED",
                        null,
                        queuedCount + " episode"
                                + (queuedCount == 1 ? "" : "s")
                                + " queued for background preprocessing.",
                        null,
                        null,
                        null,
                        Map.of(
                                "requestedEpisodeCount", ids.size(),
                                "queuedEpisodeCount", queuedCount
                        )
                )
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void processingStarted(Long workflowId, Long sourceContentId) {
        record(
                workflowId,
                TASK_TYPE,
                "STARTED",
                sourceContentId,
                "Episode preprocessing started."
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void captionValidationRequired(
            Long workflowId,
            Long sourceContentId
    ) {
        record(
                workflowId,
                "ANIME_CAPTION_VALIDATION",
                "WAITING",
                sourceContentId,
                "Analysis proxy, audio and video preprocessing are complete. Caption validation is ready."
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void preprocessingReady(Long workflowId, Long sourceContentId) {
        record(
                workflowId,
                TASK_TYPE,
                "COMPLETED",
                sourceContentId,
                "Episode preprocessing is complete."
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void preprocessingFailed(
            Long workflowId,
            Long sourceContentId,
            String errorMessage
    ) {
        record(
                workflowId,
                TASK_TYPE,
                "FAILED",
                sourceContentId,
                errorMessage
        );
    }

    private void record(
            Long workflowId,
            String taskType,
            String taskStatus,
            Long sourceContentId,
            String message
    ) {
        outboxService.recordPlatformEvent(
                new PlatformNotificationRequest(
                        PlatformNotificationKind.TASK,
                        SOURCE_SYSTEM,
                        "anime-workflow-" + workflowId,
                        taskType,
                        taskStatus,
                        null,
                        message,
                        null,
                        null,
                        null,
                        Map.of("sourceContentId", sourceContentId)
                )
        );
    }
}
