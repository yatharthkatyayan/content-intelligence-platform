package com.yatharth.contentplatform.content.admin.anime.dto;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJobResponse;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowResponse;

import java.util.List;

public record AdminAnimeEpisodeDetailResponse(
        AdminAnimeEpisodeSummaryResponse episode,
        AnimeEpisodeWorkflowResponse workflow,
        AdminAnimeVideoAnalysisResponse videoAnalysis,
        List<AdminAnimeCandidateResponse> candidates,
        List<MediaProcessingJobResponse> mediaJobs
) {
}
