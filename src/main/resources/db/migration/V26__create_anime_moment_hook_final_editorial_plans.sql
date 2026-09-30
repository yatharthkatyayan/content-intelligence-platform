CREATE TABLE anime_moment_hook_final_editorial_plans (
    id BIGSERIAL PRIMARY KEY,
    source_content_id BIGINT NOT NULL,
    source_fingerprint VARCHAR(128) NOT NULL,
    context_fingerprint VARCHAR(128) NOT NULL,
    candidate_key VARCHAR(120) NOT NULL,
    editorial_package_version VARCHAR(80) NOT NULL,
    script_version VARCHAR(80) NOT NULL,
    final_plan_version VARCHAR(80) NOT NULL,
    model VARCHAR(120) NOT NULL,
    candidate_fingerprint VARCHAR(128) NOT NULL,
    script_fingerprint VARCHAR(128) NOT NULL,
    target_short_seconds INTEGER NOT NULL,
    story_start_seconds DOUBLE PRECISION NOT NULL,
    story_end_seconds DOUBLE PRECISION NOT NULL,
    plan_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_anime_moment_hook_final_editorial_plan_source_content
        FOREIGN KEY (source_content_id)
            REFERENCES source_contents(id)
            ON DELETE CASCADE,

    CONSTRAINT ck_anime_moment_hook_final_editorial_plan_target_duration
        CHECK (target_short_seconds BETWEEN 1 AND 180),

    CONSTRAINT ck_anime_moment_hook_final_editorial_plan_story_range
        CHECK (story_start_seconds >= 0 AND story_end_seconds > story_start_seconds),

    CONSTRAINT uk_anime_moment_hook_final_editorial_plan_identity
        UNIQUE (
            source_content_id,
            source_fingerprint,
            context_fingerprint,
            candidate_key,
            final_plan_version,
            model
        )
);

CREATE INDEX idx_anime_moment_hook_final_editorial_plan_source
    ON anime_moment_hook_final_editorial_plans(source_content_id, updated_at DESC);

CREATE INDEX idx_anime_moment_hook_final_editorial_plan_candidate
    ON anime_moment_hook_final_editorial_plans(source_content_id, candidate_key, updated_at DESC);
