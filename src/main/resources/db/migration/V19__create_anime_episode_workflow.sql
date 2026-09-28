CREATE TABLE anime_episode_workflows (
    id BIGSERIAL PRIMARY KEY,
    source_content_id BIGINT NOT NULL UNIQUE,
    status VARCHAR(40) NOT NULL,
    stage VARCHAR(50) NOT NULL,
    retry_count INTEGER NOT NULL DEFAULT 0,
    next_attempt_at TIMESTAMPTZ,
    worker_id VARCHAR(100),
    error_message TEXT,
    discovered_candidates_json TEXT,
    discovered_candidate_count INTEGER,
    started_at TIMESTAMPTZ,
    audio_completed_at TIMESTAMPTZ,
    video_completed_at TIMESTAMPTZ,
    planning_completed_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_anime_episode_workflow_source_content
        FOREIGN KEY (source_content_id)
            REFERENCES source_contents(id)
            ON DELETE CASCADE
);

CREATE INDEX idx_anime_episode_workflows_queue
    ON anime_episode_workflows(status, next_attempt_at, created_at);

CREATE TABLE anime_episode_video_analyses (
    id BIGSERIAL PRIMARY KEY,
    source_content_id BIGINT NOT NULL,
    source_fingerprint VARCHAR(128) NOT NULL,
    analysis_version VARCHAR(50) NOT NULL,
    episode_duration_seconds DOUBLE PRECISION NOT NULL,
    chunk_seconds INTEGER NOT NULL,
    edit_count INTEGER NOT NULL,
    edits_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_anime_episode_video_analysis_source_content
        FOREIGN KEY (source_content_id)
            REFERENCES source_contents(id)
            ON DELETE CASCADE,

    CONSTRAINT uk_anime_episode_video_analysis_identity
        UNIQUE (source_content_id, source_fingerprint, analysis_version)
);

CREATE INDEX idx_anime_episode_video_analysis_source_content
    ON anime_episode_video_analyses(source_content_id);
