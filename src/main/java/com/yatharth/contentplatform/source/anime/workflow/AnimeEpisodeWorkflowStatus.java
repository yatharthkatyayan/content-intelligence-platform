package com.yatharth.contentplatform.source.anime.workflow;

public enum AnimeEpisodeWorkflowStatus {
    QUEUED,
    PROCESSING,
    WAITING_FOR_CAPTION_VALIDATION,
    WAITING_FOR_INTELLIGENCE,
    READY,
    PAUSED,
    COMPLETED,
    COMPLETED_WITH_FAILURES,
    FAILED
}

