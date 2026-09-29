CREATE TABLE anime_moment_hook_editorial_packages (
    id BIGSERIAL PRIMARY KEY,
    source_content_id BIGINT NOT NULL,
    source_fingerprint VARCHAR(128) NOT NULL,
    context_fingerprint VARCHAR(128) NOT NULL,
    package_version VARCHAR(80) NOT NULL,
    model VARCHAR(120) NOT NULL,
    candidate_count INTEGER NOT NULL,
    package_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_anime_moment_hook_editorial_packages_source_content
        FOREIGN KEY (source_content_id)
            REFERENCES source_contents(id)
            ON DELETE CASCADE,

    CONSTRAINT uk_anime_moment_hook_editorial_package_identity
        UNIQUE (
            source_content_id,
            source_fingerprint,
            context_fingerprint,
            package_version,
            model
        )
);

CREATE INDEX idx_anime_moment_hook_editorial_packages_source
    ON anime_moment_hook_editorial_packages(source_content_id, updated_at DESC);
