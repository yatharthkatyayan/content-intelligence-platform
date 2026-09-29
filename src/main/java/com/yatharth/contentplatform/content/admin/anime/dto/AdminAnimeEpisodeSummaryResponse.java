package com.yatharth.contentplatform.content.admin.anime.dto;

import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowStage;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowStatus;

import java.time.Instant;

public record AdminAnimeEpisodeSummaryResponse(
        Long sourceContentId,
        String animeName,
        String episodeTitle,
        String localMediaUrl,
        Integer durationSeconds,
        Instant discoveredAt,
        AdminAnimeEpisodeState state,
        long sourceSegmentCount,
        Long workflowId,
        AnimeEpisodeWorkflowStatus workflowStatus,
        AnimeEpisodeWorkflowStage workflowStage,
        Integer workflowRetryCount,
        Instant nextAttemptAt,
        String workflowError,
        boolean audioPreprocessed,
        boolean videoPreprocessed,
        boolean episodeIntelligenceComplete,
        boolean preprocessingComplete,
        Integer discoveredCandidateCount,
        long totalMediaJobs,
        long queuedMediaJobs,
        long processingMediaJobs,
        long pausedMediaJobs,
        long completedMediaJobs,
        long failedMediaJobs,
        Instant updatedAt
) {
}

