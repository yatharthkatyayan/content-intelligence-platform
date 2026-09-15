CREATE TABLE script_source_segments (
                                        id BIGSERIAL PRIMARY KEY,

                                        script_id BIGINT NOT NULL,

                                        source_segment_id BIGINT NOT NULL,

                                        selection_order INTEGER NOT NULL,

                                        relevance_score DOUBLE PRECISION,

                                        created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

                                        CONSTRAINT fk_script_source_segments_script
                                            FOREIGN KEY (script_id)
                                                REFERENCES scripts(id)
                                                ON DELETE CASCADE,

                                        CONSTRAINT fk_script_source_segments_source_segment
                                            FOREIGN KEY (source_segment_id)
                                                REFERENCES source_segments(id)
                                                ON DELETE CASCADE,

                                        CONSTRAINT uk_script_source_segments_order
                                            UNIQUE (script_id, selection_order),

                                        CONSTRAINT uk_script_source_segments_segment
                                            UNIQUE (script_id, source_segment_id)
);

CREATE INDEX idx_script_source_segments_script_id
    ON script_source_segments(script_id);

CREATE INDEX idx_script_source_segments_source_segment_id
    ON script_source_segments(source_segment_id);