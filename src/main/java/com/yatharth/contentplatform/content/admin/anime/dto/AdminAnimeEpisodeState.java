package com.yatharth.contentplatform.content.admin.anime.dto;

public enum AdminAnimeEpisodeState {
    INGESTED,
    PREPROCESSING_QUEUED,
    PREPROCESSING,
    READY,
    CREATIVE_QUEUED,
    CREATIVE_PLANNING,
    MEDIA_QUEUED,
    RENDERING,
    PAUSED,
    FAILED,
    COMPLETED,
    COMPLETED_WITH_FAILURES
}
