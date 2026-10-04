ALTER TABLE media_job_notification_events
    RENAME TO platform_notification_events;

ALTER TABLE platform_notification_events
    ALTER COLUMN media_job_id DROP NOT NULL;

ALTER TABLE platform_notification_events
    ALTER COLUMN job_type DROP NOT NULL;

ALTER TABLE platform_notification_events
    ALTER COLUMN to_status DROP NOT NULL;

ALTER TABLE platform_notification_events
    ADD COLUMN notification_kind VARCHAR(30) NOT NULL DEFAULT 'MEDIA_JOB',
    ADD COLUMN source_system VARCHAR(50),
    ADD COLUMN task_id VARCHAR(128),
    ADD COLUMN task_type VARCHAR(100),
    ADD COLUMN task_status VARCHAR(30),
    ADD COLUMN title VARCHAR(160),
    ADD COLUMN message TEXT,
    ADD COLUMN elapsed_seconds DOUBLE PRECISION,
    ADD COLUMN action_label VARCHAR(80),
    ADD COLUMN action_url TEXT,
    ADD COLUMN metadata_json TEXT;

CREATE INDEX idx_platform_notification_task
    ON platform_notification_events (
        source_system,
        task_id,
        created_at
    );

CREATE UNIQUE INDEX uq_platform_notification_task_status
    ON platform_notification_events (
        source_system,
        task_id,
        task_status
    )
    WHERE task_id IS NOT NULL
      AND task_status IS NOT NULL;
