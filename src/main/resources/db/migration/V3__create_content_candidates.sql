CREATE TABLE content_candidates (
                                    id BIGSERIAL PRIMARY KEY,

                                    source_content_id BIGINT NOT NULL,

                                    status VARCHAR(30) NOT NULL,

                                    virality_score DOUBLE PRECISION,
                                    audience_fit_score DOUBLE PRECISION,
                                    freshness_score DOUBLE PRECISION,
                                    topic_relevance_score DOUBLE PRECISION,
                                    transformation_potential_score DOUBLE PRECISION,
                                    novelty_score DOUBLE PRECISION,
                                    risk_penalty DOUBLE PRECISION,
                                    opportunity_score DOUBLE PRECISION,

                                    analyzed_at TIMESTAMP WITH TIME ZONE,
                                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

                                    CONSTRAINT fk_content_candidates_source_content
                                        FOREIGN KEY (source_content_id)
                                            REFERENCES source_contents(id)
);

CREATE INDEX idx_candidate_status
    ON content_candidates(status);

CREATE INDEX idx_candidate_score
    ON content_candidates(opportunity_score);

CREATE INDEX idx_candidate_source_content
    ON content_candidates(source_content_id);