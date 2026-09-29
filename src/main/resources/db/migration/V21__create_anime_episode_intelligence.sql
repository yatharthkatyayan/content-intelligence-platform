CREATE TABLE anime_episode_intelligence (
    id BIGSERIAL PRIMARY KEY,
    source_content_id BIGINT NOT NULL,
    source_fingerprint VARCHAR(128) NOT NULL,
    analysis_version VARCHAR(80) NOT NULL,
    model VARCHAR(120) NOT NULL,
    processing_mode VARCHAR(40) NOT NULL,
    episode_duration_seconds DOUBLE PRECISION NOT NULL,
    candidate_count INTEGER NOT NULL,
    protected_moment_count INTEGER NOT NULL,
    intelligence_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_anime_episode_intelligence_source_content
        FOREIGN KEY (source_content_id)
            REFERENCES source_contents(id)
            ON DELETE CASCADE,

    CONSTRAINT uk_anime_episode_intelligence_identity
        UNIQUE (
            source_content_id,
            source_fingerprint,
            analysis_version,
            model
        )
);

CREATE INDEX idx_anime_episode_intelligence_source
    ON anime_episode_intelligence(source_content_id, created_at DESC);
