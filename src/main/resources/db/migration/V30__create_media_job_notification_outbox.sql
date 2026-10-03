CREATE TABLE media_job_notification_events (
    id BIGSERIAL PRIMARY KEY,
    media_job_id BIGINT NOT NULL,
    job_type VARCHAR(30) NOT NULL,
    source_content_id BIGINT,
    candidate_key VARCHAR(128),
    from_status VARCHAR(20),
    to_status VARCHAR(20) NOT NULL,
    job_retry_count INTEGER NOT NULL DEFAULT 0,
    output_file_path TEXT,
    duration_seconds INTEGER,
    error_message TEXT,
    delivery_status VARCHAR(20) NOT NULL,
    delivery_attempt_count INTEGER NOT NULL DEFAULT 0,
    next_attempt_at TIMESTAMPTZ,
    last_delivery_error TEXT,
    occurred_at TIMESTAMPTZ NOT NULL,
    delivered_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_media_job_notification_media_job
        FOREIGN KEY (media_job_id)
        REFERENCES media_processing_jobs(id)
        ON DELETE CASCADE
);

CREATE INDEX idx_media_job_notification_delivery
    ON media_job_notification_events (
        delivery_status,
        next_attempt_at,
        created_at
    );

CREATE INDEX idx_media_job_notification_media_job
    ON media_job_notification_events (
        media_job_id,
        created_at
    );
