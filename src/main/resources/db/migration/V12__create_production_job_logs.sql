CREATE TABLE content_production_job_logs (
                                             id BIGSERIAL PRIMARY KEY,

                                             production_job_id BIGINT NOT NULL,

                                             level VARCHAR(20) NOT NULL,

                                             message TEXT NOT NULL,

                                             created_at TIMESTAMP WITH TIME ZONE NOT NULL,

                                             CONSTRAINT fk_production_job_logs_job
                                                 FOREIGN KEY (production_job_id)
                                                     REFERENCES content_production_jobs(id)
                                                     ON DELETE CASCADE
);

CREATE INDEX idx_production_job_logs_job_created
    ON content_production_job_logs(production_job_id, created_at);