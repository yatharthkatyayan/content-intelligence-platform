package com.yatharth.contentplatform.source.anime.workflow;

public enum AnimeEpisodeWorkflowStatus {
    QUEUED,
    PROCESSING,
    READY,
    PAUSED,
    COMPLETED,
    COMPLETED_WITH_FAILURES,
    FAILED
}
