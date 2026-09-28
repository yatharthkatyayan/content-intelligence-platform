package com.yatharth.contentplatform.source.anime.workflow;

import java.time.Instant;

public record AnimeEpisodeWorkflowResponse(
        Long workflowId,
        Long sourceContentId,
        AnimeEpisodeWorkflowStatus status,
        AnimeEpisodeWorkflowStage stage,
        Integer retryCount,
        Instant nextAttemptAt,
        String errorMessage,
        Integer discoveredCandidateCount,
        Instant startedAt,
        Instant audioCompletedAt,
        Instant videoCompletedAt,
        Instant planningCompletedAt,
        Instant completedAt,
        Instant createdAt,
        Instant updatedAt
) {
    public static AnimeEpisodeWorkflowResponse from(
            AnimeEpisodeWorkflow workflow
    ) {
        return new AnimeEpisodeWorkflowResponse(
                workflow.getId(),
                workflow.getSourceContent().getId(),
                workflow.getStatus(),
                workflow.getStage(),
                workflow.getRetryCount(),
                workflow.getNextAttemptAt(),
                workflow.getErrorMessage(),
                workflow.getDiscoveredCandidateCount(),
                workflow.getStartedAt(),
                workflow.getAudioCompletedAt(),
                workflow.getVideoCompletedAt(),
                workflow.getPlanningCompletedAt(),
                workflow.getCompletedAt(),
                workflow.getCreatedAt(),
                workflow.getUpdatedAt()
        );
    }
}
