-- Fix existing V18 payload constraint rejecting REVIEW_ARTIFACT jobs created by
-- RenderedShortArtifactService.ensureGeneratedVideoAccess().
-- Preserve the original STANDARD_ASSEMBLY and CREATIVE_RENDER requirements.
-- A review artifact is a completed existing local MP4, not a production job.
ALTER TABLE media_processing_jobs
    DROP CONSTRAINT ck_media_processing_jobs_payload;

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
            OR
            (
                job_type = 'REVIEW_ARTIFACT'
                    AND production_job_id IS NULL
                    AND script_id IS NULL
                    AND source_content_id IS NULL
                    AND candidate_key IS NULL
                    AND candidate_index IS NULL
                    AND creative_render_request_json IS NULL
                    AND output_file_path IS NOT NULL
                    AND render_revision IS NOT NULL
                    AND status = 'COMPLETED'
            )
        );
