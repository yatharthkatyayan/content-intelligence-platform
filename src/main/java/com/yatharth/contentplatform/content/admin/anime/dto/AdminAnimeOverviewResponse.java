package com.yatharth.contentplatform.content.admin.anime.dto;

public record AdminAnimeOverviewResponse(
        long totalEpisodes,
        long episodesWithoutWorkflow,
        long queuedEpisodes,
        long processingEpisodes,
        long readyEpisodes,
        long pausedEpisodes,
        long failedEpisodes,
        long completedEpisodes,
        long creativePlanningEpisodes,
        long mediaRenderingEpisodes,
        long totalCreativeMediaJobs,
        long queuedMediaJobs,
        long processingMediaJobs,
        long pausedMediaJobs,
        long completedMediaJobs,
        long failedMediaJobs
) {
}
