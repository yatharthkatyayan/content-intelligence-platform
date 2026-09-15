CREATE TABLE content_production_jobs (
                                         id BIGSERIAL PRIMARY KEY,

                                         idea_id BIGINT NOT NULL,

                                         status VARCHAR(40) NOT NULL,

                                         current_stage VARCHAR(40),

                                         error_message TEXT,

                                         retry_count INTEGER NOT NULL DEFAULT 0,

                                         started_at TIMESTAMP WITH TIME ZONE,

                                         completed_at TIMESTAMP WITH TIME ZONE,

                                         created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

                                         updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

                                         CONSTRAINT fk_content_production_jobs_idea
                                             FOREIGN KEY (idea_id)
                                                 REFERENCES content_ideas(id)
                                                 ON DELETE CASCADE,

                                         CONSTRAINT uk_content_production_jobs_idea
                                             UNIQUE (idea_id)
);

CREATE INDEX idx_content_production_jobs_status
    ON content_production_jobs(status);

CREATE INDEX idx_content_production_jobs_current_stage
    ON content_production_jobs(current_stage);