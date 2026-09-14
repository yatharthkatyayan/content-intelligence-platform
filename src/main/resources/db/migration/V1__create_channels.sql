CREATE TABLE channels (
                          id BIGSERIAL PRIMARY KEY,

                          name VARCHAR(100) NOT NULL,
                          niche VARCHAR(200) NOT NULL,
                          language VARCHAR(20) NOT NULL,

                          target_countries JSONB NOT NULL,

                          content_type VARCHAR(30) NOT NULL,

                          target_duration_seconds INTEGER NOT NULL,
                          daily_video_target INTEGER NOT NULL,

                          originality_threshold INTEGER NOT NULL,
                          quality_threshold INTEGER NOT NULL,
                          risk_threshold INTEGER NOT NULL,

                          enabled BOOLEAN NOT NULL DEFAULT TRUE,

                          created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                          updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);