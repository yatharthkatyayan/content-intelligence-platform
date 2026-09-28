ALTER TABLE media_processing_jobs
    ALTER COLUMN production_job_id DROP NOT NULL;

ALTER TABLE media_processing_jobs
    ALTER COLUMN script_id DROP NOT NULL;

ALTER TABLE media_processing_jobs
    ADD COLUMN job_type VARCHAR(30) NOT NULL DEFAULT 'STANDARD_ASSEMBLY',
    ADD COLUMN source_content_id BIGINT,
    ADD COLUMN candidate_key VARCHAR(128),
    ADD COLUMN candidate_index INTEGER,
    ADD COLUMN creative_render_request_json TEXT;

ALTER TABLE media_processing_jobs
    ADD CONSTRAINT fk_media_processing_jobs_source_content
        FOREIGN KEY (source_content_id)
            REFERENCES source_contents(id)
            ON DELETE CASCADE;

ALTER TABLE media_processing_jobs
    ADD CONSTRAINT ck_media_processing_jobs_payload
        CHECK (
            (
                job_type = 'STANDARD_ASSEMBLY'
                    AND production_job_id IS NOT NULL
                    AND script_id IS NOT NULL
            )
            OR
            (
                job_type = 'CREATIVE_RENDER'
                    AND source_content_id IS NOT NULL
                    AND candidate_key IS NOT NULL
                    AND candidate_index IS NOT NULL
                    AND candidate_index >= 0
                    AND creative_render_request_json IS NOT NULL
            )
        );

CREATE INDEX idx_media_processing_jobs_source_content_id
    ON media_processing_jobs(source_content_id);

CREATE UNIQUE INDEX uk_media_processing_jobs_creative_candidate
    ON media_processing_jobs(source_content_id, candidate_key)
    WHERE job_type = 'CREATIVE_RENDER';
