package com.yatharth.contentplatform.source.anime.workflow;

public enum AnimeEpisodeWorkflowStatus {
    QUEUED,
    PROCESSING,
    WAITING_FOR_TRANSCRIPT_VERIFICATION,
    WAITING_FOR_INTELLIGENCE,
    READY,
    PAUSED,
    COMPLETED,
    COMPLETED_WITH_FAILURES,
    FAILED
}

