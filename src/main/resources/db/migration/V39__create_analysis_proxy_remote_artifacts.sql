CREATE TABLE analysis_proxy_remote_artifacts (
    id BIGSERIAL PRIMARY KEY,
    source_content_id BIGINT NOT NULL UNIQUE REFERENCES source_contents(id),
    provider VARCHAR(30) NOT NULL,
    status VARCHAR(20) NOT NULL,
    object_key TEXT,
    bucket VARCHAR(255),
    size_bytes BIGINT,
    artifact_fingerprint VARCHAR(64),
    uploaded_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    remote_deleted_at TIMESTAMPTZ,
    last_error TEXT,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX idx_analysis_proxy_remote_artifact_cleanup
    ON analysis_proxy_remote_artifacts(status, expires_at);
