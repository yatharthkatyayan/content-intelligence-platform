ALTER TABLE media_processing_jobs
    ADD COLUMN render_revision VARCHAR(64);

DROP INDEX IF EXISTS uk_media_processing_jobs_creative_candidate;

CREATE UNIQUE INDEX uk_media_processing_jobs_creative_candidate_revision
    ON media_processing_jobs(source_content_id, candidate_key, render_revision)
    WHERE job_type = 'CREATIVE_RENDER'
      AND render_revision IS NOT NULL;

CREATE INDEX idx_media_processing_jobs_creative_candidate_created
    ON media_processing_jobs(source_content_id, candidate_key, created_at DESC)
    WHERE job_type = 'CREATIVE_RENDER';
