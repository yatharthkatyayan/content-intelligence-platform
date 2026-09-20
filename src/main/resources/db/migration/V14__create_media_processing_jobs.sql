CREATE TABLE media_processing_jobs (
                                       id BIGSERIAL PRIMARY KEY,

                                       production_job_id BIGINT NOT NULL UNIQUE,

                                       script_id BIGINT NOT NULL,

                                       status VARCHAR(20) NOT NULL,

                                       worker_id VARCHAR(100),

                                       queued_at TIMESTAMP WITH TIME ZONE NOT NULL,

                                       started_at TIMESTAMP WITH TIME ZONE,

                                       completed_at TIMESTAMP WITH TIME ZONE,

                                       output_file_path TEXT,

                                       duration_seconds INTEGER,

                                       error_message TEXT,

                                       created_at TIMESTAMP WITH TIME ZONE NOT NULL,

                                       updated_at TIMESTAMP WITH TIME ZONE NOT NULL,

                                       CONSTRAINT fk_media_processing_jobs_production_job
                                           FOREIGN KEY (production_job_id)
                                               REFERENCES content_production_jobs(id)
                                               ON DELETE CASCADE
);

CREATE INDEX idx_media_processing_jobs_status_created_at
    ON media_processing_jobs(status, created_at);

CREATE INDEX idx_media_processing_jobs_production_job_id
    ON media_processing_jobs(production_job_id);