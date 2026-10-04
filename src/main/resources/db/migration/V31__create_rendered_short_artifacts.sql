CREATE TABLE rendered_short_artifacts (
    id BIGSERIAL PRIMARY KEY,
    media_job_id BIGINT NOT NULL,
    provider VARCHAR(30) NOT NULL,
    status VARCHAR(20) NOT NULL,
    object_key TEXT,
    bucket VARCHAR(255),
    size_bytes BIGINT,
    artifact_fingerprint VARCHAR(64),
    attempt_count INTEGER NOT NULL DEFAULT 0,
    next_attempt_at TIMESTAMPTZ,
    last_error TEXT,
    uploaded_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_rendered_short_artifacts_media_job_id
        UNIQUE (media_job_id),
    CONSTRAINT fk_rendered_short_artifacts_media_job
        FOREIGN KEY (media_job_id)
        REFERENCES media_processing_jobs(id)
        ON DELETE CASCADE
);

CREATE INDEX idx_rendered_short_artifact_delivery
    ON rendered_short_artifacts (
        status,
        next_attempt_at,
        created_at
    );
