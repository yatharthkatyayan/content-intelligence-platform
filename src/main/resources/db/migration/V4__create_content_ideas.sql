CREATE TABLE content_ideas (
                               id BIGSERIAL PRIMARY KEY,

                               candidate_id BIGINT NOT NULL,

                               title VARCHAR(500) NOT NULL,

                               hook VARCHAR(1000) NOT NULL,

                               angle VARCHAR(2000) NOT NULL,

                               description VARCHAR(5000),

                               status VARCHAR(30) NOT NULL,

                               originality_score DOUBLE PRECISION,

                               audience_fit_score DOUBLE PRECISION,

                               transformation_score DOUBLE PRECISION,

                               created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

                               updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

                               CONSTRAINT fk_content_ideas_candidate
                                   FOREIGN KEY (candidate_id)
                                       REFERENCES content_candidates(id),

                               CONSTRAINT uk_content_ideas_candidate
                                   UNIQUE (candidate_id)
);

CREATE INDEX idx_content_ideas_status
    ON content_ideas(status);

CREATE INDEX idx_content_ideas_candidate
    ON content_ideas(candidate_id);