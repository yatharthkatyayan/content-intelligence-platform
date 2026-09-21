ALTER TABLE media_processing_jobs
    ADD COLUMN retry_count INTEGER NOT NULL DEFAULT 0;

ALTER TABLE media_processing_jobs
    ADD COLUMN next_attempt_at TIMESTAMP WITH TIME ZONE;

CREATE INDEX idx_media_processing_jobs_queue
    ON media_processing_jobs (
                              status,
                              next_attempt_at,
                              created_at
        );