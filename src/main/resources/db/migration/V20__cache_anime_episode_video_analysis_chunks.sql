CREATE TABLE anime_episode_video_analysis_chunks (
    id BIGSERIAL PRIMARY KEY,
    source_content_id BIGINT NOT NULL,
    source_fingerprint VARCHAR(128) NOT NULL,
    analysis_version VARCHAR(50) NOT NULL,
    start_time_seconds DOUBLE PRECISION NOT NULL,
    end_time_seconds DOUBLE PRECISION NOT NULL,
    edit_count INTEGER NOT NULL,
    edits_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_anime_episode_video_analysis_chunk_source_content
        FOREIGN KEY (source_content_id)
            REFERENCES source_contents(id)
            ON DELETE CASCADE,

    CONSTRAINT uk_anime_episode_video_analysis_chunk_identity
        UNIQUE (
            source_content_id,
            source_fingerprint,
            analysis_version,
            start_time_seconds,
            end_time_seconds
        )
);

CREATE INDEX idx_anime_episode_video_analysis_chunks_source
    ON anime_episode_video_analysis_chunks(
        source_content_id,
        source_fingerprint,
        analysis_version
    );
