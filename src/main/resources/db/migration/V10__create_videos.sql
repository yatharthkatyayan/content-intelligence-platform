CREATE TABLE videos (
                        id BIGSERIAL PRIMARY KEY,
                        idea_id BIGINT NOT NULL,
                        title VARCHAR(500) NOT NULL,
                        file_path TEXT NOT NULL,
                        duration_seconds INTEGER NOT NULL,
                        status VARCHAR(30) NOT NULL,
                        quality_score DOUBLE PRECISION,
                        risk_score DOUBLE PRECISION,
                        created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

                        CONSTRAINT fk_videos_content_idea
                            FOREIGN KEY (idea_id)
                                REFERENCES content_ideas(id)
                                ON DELETE CASCADE,

                        CONSTRAINT uk_videos_idea
                            UNIQUE (idea_id)
);

CREATE INDEX idx_videos_status
    ON videos(status);

CREATE INDEX idx_videos_idea_id
    ON videos(idea_id);