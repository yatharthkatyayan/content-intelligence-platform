ALTER TABLE publications
    ALTER COLUMN video_id DROP NOT NULL;

ALTER TABLE publications
    ADD COLUMN media_job_id BIGINT,
    ADD COLUMN final_title VARCHAR(100),
    ADD COLUMN final_description TEXT,
    ADD COLUMN final_tags TEXT,
    ADD COLUMN proposed_publish_at TIMESTAMP WITH TIME ZONE,
    ADD COLUMN queued_at TIMESTAMP WITH TIME ZONE,
    ADD COLUMN uploaded_at TIMESTAMP WITH TIME ZONE,
    ADD COLUMN approved_at TIMESTAMP WITH TIME ZONE,
    ADD COLUMN scheduled_at TIMESTAMP WITH TIME ZONE,
    ADD COLUMN published_at TIMESTAMP WITH TIME ZONE,
    ADD COLUMN next_attempt_at TIMESTAMP WITH TIME ZONE,
    ADD COLUMN last_attempt_at TIMESTAMP WITH TIME ZONE,
    ADD COLUMN retry_count INTEGER NOT NULL DEFAULT 0;

ALTER TABLE publications
    ADD CONSTRAINT uq_publications_media_job UNIQUE (media_job_id);

ALTER TABLE publications
    ADD CONSTRAINT fk_publications_media_job
        FOREIGN KEY (media_job_id)
            REFERENCES media_processing_jobs(id)
            ON DELETE RESTRICT;

ALTER TABLE publications
    ADD CONSTRAINT chk_publications_exactly_one_target
        CHECK (
            (video_id IS NOT NULL AND media_job_id IS NULL)
            OR
            (video_id IS NULL AND media_job_id IS NOT NULL)
        );

UPDATE publications
SET status = 'PENDING_UPLOAD',
    queued_at = COALESCE(queued_at, created_at),
    next_attempt_at = COALESCE(next_attempt_at, NOW()),
    retry_count = 0
WHERE youtube_video_id IS NULL
  AND status IN ('PENDING_APPROVAL', 'APPROVED', 'UPLOADING');

CREATE INDEX idx_publications_queue_due
    ON publications(status, next_attempt_at);

CREATE INDEX idx_publications_publish_at
    ON publications(status, proposed_publish_at);
