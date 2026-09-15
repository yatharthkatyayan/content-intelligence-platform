CREATE TABLE source_segments (
                                 id BIGSERIAL PRIMARY KEY,

                                 source_content_id BIGINT NOT NULL,

                                 segment_index INTEGER NOT NULL,

                                 start_time_seconds INTEGER,
                                 end_time_seconds INTEGER,

                                 text TEXT NOT NULL,

                                 created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

                                 CONSTRAINT fk_source_segments_source_content
                                     FOREIGN KEY (source_content_id)
                                         REFERENCES source_contents(id)
                                         ON DELETE CASCADE,

                                 CONSTRAINT uk_source_segments_content_index
                                     UNIQUE (source_content_id, segment_index)
);

CREATE INDEX idx_source_segments_source_content_id
    ON source_segments(source_content_id);