CREATE TABLE production_job_logs (
                                     id BIGSERIAL PRIMARY KEY,

                                     job_id BIGINT NOT NULL,

                                     level VARCHAR(10) NOT NULL,

                                     message TEXT NOT NULL,

                                     created_at TIMESTAMP WITH TIME ZONE NOT NULL,

                                     CONSTRAINT fk_production_job_logs_job
                                         FOREIGN KEY (job_id)
                                             REFERENCES content_production_jobs(id)
                                             ON DELETE CASCADE
);

CREATE INDEX idx_production_job_logs_job_id
    ON production_job_logs(job_id);

CREATE INDEX idx_production_job_logs_created_at
    ON production_job_logs(created_at);