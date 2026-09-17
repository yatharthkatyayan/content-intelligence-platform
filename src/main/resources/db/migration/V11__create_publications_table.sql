CREATE TABLE publications (
                              id BIGSERIAL PRIMARY KEY,

                              video_id BIGINT NOT NULL UNIQUE,

                              status VARCHAR(30) NOT NULL,

                              youtube_video_id VARCHAR(50),

                              youtube_url VARCHAR(255),

                              privacy_status VARCHAR(20),

                              error_message TEXT,

                              created_at TIMESTAMP WITH TIME ZONE NOT NULL,

                              updated_at TIMESTAMP WITH TIME ZONE NOT NULL,

                              CONSTRAINT fk_publications_video
                                  FOREIGN KEY (video_id)
                                      REFERENCES videos(id)
                                      ON DELETE RESTRICT
);

CREATE INDEX idx_publications_status
    ON publications(status);