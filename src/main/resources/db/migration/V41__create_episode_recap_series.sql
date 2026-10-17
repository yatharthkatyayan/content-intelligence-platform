-- Separate, idempotent series/part orchestration. The legacy single-video EPISODE_RECAP
-- and existing Moment Hook, media jobs, scripts and Highlights are unchanged.
CREATE TABLE episode_recap_series (
    id BIGSERIAL PRIMARY KEY,
    source_content_id BIGINT NOT NULL REFERENCES source_contents(id) ON DELETE CASCADE,
    source_fingerprint VARCHAR(128) NOT NULL,
    series_revision VARCHAR(64) NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'DRAFT',
    total_parts INTEGER NOT NULL,
    required_beat_ids_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uk_episode_recap_series_identity UNIQUE (source_content_id, source_fingerprint, series_revision),
    CONSTRAINT ck_episode_recap_series_part_count CHECK (total_parts BETWEEN 2 AND 12),
    CONSTRAINT ck_episode_recap_series_status CHECK (status IN ('DRAFT', 'SOURCE_VERIFIED', 'READY_FOR_EDITORIAL'))
);
CREATE INDEX idx_episode_recap_series_source ON episode_recap_series(source_content_id, updated_at DESC);

CREATE TABLE episode_recap_parts (
    id BIGSERIAL PRIMARY KEY,
    series_id BIGINT NOT NULL REFERENCES episode_recap_series(id) ON DELETE CASCADE,
    part_number INTEGER NOT NULL,
    source_start_seconds DOUBLE PRECISION NOT NULL,
    source_end_seconds DOUBLE PRECISION NOT NULL,
    target_duration_seconds INTEGER NOT NULL,
    title VARCHAR(500) NOT NULL,
    narration_outline TEXT NOT NULL,
    ending_hook VARCHAR(1000) NOT NULL,
    beat_ids_json TEXT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'DRAFT',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uk_episode_recap_parts_identity UNIQUE (series_id, part_number),
    CONSTRAINT ck_episode_recap_parts_number CHECK (part_number BETWEEN 1 AND 12),
    CONSTRAINT ck_episode_recap_parts_range CHECK (source_start_seconds >= 0 AND source_end_seconds > source_start_seconds),
    CONSTRAINT ck_episode_recap_parts_duration CHECK (target_duration_seconds BETWEEN 1 AND 180),
    CONSTRAINT ck_episode_recap_parts_status CHECK (status IN ('DRAFT', 'SOURCE_VERIFIED', 'SCRIPT_LOCKED', 'RENDER_QUEUED', 'QA_REVIEW', 'QA_ACCEPTED', 'RIGHTS_PENDING', 'RELEASE_ELIGIBLE', 'MANUALLY_PUBLISHED', 'FAILED'))
);
CREATE INDEX idx_episode_recap_parts_series ON episode_recap_parts(series_id, part_number);
