CREATE TABLE scripts (
                         id BIGSERIAL PRIMARY KEY,

                         idea_id BIGINT NOT NULL,

                         title TEXT NOT NULL,
                         hook TEXT NOT NULL,
                         body TEXT NOT NULL,
                         call_to_action TEXT NOT NULL,

                         estimated_duration_seconds INTEGER NOT NULL,

                         status VARCHAR(30) NOT NULL,

                         created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                         updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

                         CONSTRAINT fk_scripts_content_idea
                             FOREIGN KEY (idea_id)
                                 REFERENCES content_ideas(id)
                                 ON DELETE CASCADE
);

CREATE INDEX idx_scripts_idea_id
    ON scripts(idea_id);

CREATE INDEX idx_scripts_status
    ON scripts(status);