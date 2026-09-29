CREATE TABLE anime_moment_hook_editorial_scripts (
    id BIGSERIAL PRIMARY KEY,
    source_content_id BIGINT NOT NULL,
    source_fingerprint VARCHAR(128) NOT NULL,
    context_fingerprint VARCHAR(128) NOT NULL,
    candidate_key VARCHAR(120) NOT NULL,
    editorial_package_version VARCHAR(80) NOT NULL,
    script_version VARCHAR(80) NOT NULL,
    model VARCHAR(120) NOT NULL,
    target_short_seconds INTEGER NOT NULL,
    script_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_anime_moment_hook_editorial_scripts_source_content
        FOREIGN KEY (source_content_id)
            REFERENCES source_contents(id)
            ON DELETE CASCADE,

    CONSTRAINT ck_anime_moment_hook_editorial_scripts_target_duration
        CHECK (target_short_seconds BETWEEN 1 AND 180),

    CONSTRAINT uk_anime_moment_hook_editorial_script_identity
        UNIQUE (
            source_content_id,
            source_fingerprint,
            context_fingerprint,
            candidate_key,
            script_version,
            model
        )
);

CREATE INDEX idx_anime_moment_hook_editorial_scripts_source
    ON anime_moment_hook_editorial_scripts(source_content_id, updated_at DESC);

CREATE INDEX idx_anime_moment_hook_editorial_scripts_candidate
    ON anime_moment_hook_editorial_scripts(source_content_id, candidate_key, updated_at DESC);
