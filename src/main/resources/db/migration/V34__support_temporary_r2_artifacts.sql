ALTER TABLE rendered_short_artifacts
    ADD COLUMN remote_deleted_at TIMESTAMPTZ;

CREATE INDEX idx_rendered_short_artifact_cleanup
    ON rendered_short_artifacts (
        status,
        uploaded_at,
        id
    );
