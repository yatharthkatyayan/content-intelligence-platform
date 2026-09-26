CREATE TABLE anime_dub_transcripts (
                                       id BIGSERIAL PRIMARY KEY,

                                       source_content_id BIGINT NOT NULL,

                                       source_fingerprint VARCHAR(128) NOT NULL,
                                       config_fingerprint VARCHAR(128) NOT NULL,

                                       audio_stream_index INTEGER NOT NULL,
                                       language VARCHAR(32) NOT NULL,

                                       engine VARCHAR(64) NOT NULL,
                                       model_name VARCHAR(128) NOT NULL,

                                       transcript_text TEXT NOT NULL,
                                       word_count INTEGER NOT NULL,

                                       created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                       updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

                                       CONSTRAINT fk_anime_dub_transcripts_source_content
                                           FOREIGN KEY (source_content_id)
                                               REFERENCES source_contents(id)
                                               ON DELETE CASCADE,

                                       CONSTRAINT uk_anime_dub_transcripts_source_content
                                           UNIQUE (source_content_id)
);

CREATE INDEX idx_anime_dub_transcripts_source_content_id
    ON anime_dub_transcripts(source_content_id);

CREATE TABLE anime_dub_transcript_words (
                                            id BIGSERIAL PRIMARY KEY,

                                            transcript_id BIGINT NOT NULL,
                                            word_index INTEGER NOT NULL,

                                            text VARCHAR(500) NOT NULL,
                                            start_time_seconds DOUBLE PRECISION NOT NULL,
                                            end_time_seconds DOUBLE PRECISION NOT NULL,
                                            confidence DOUBLE PRECISION,

                                            CONSTRAINT fk_anime_dub_transcript_words_transcript
                                                FOREIGN KEY (transcript_id)
                                                    REFERENCES anime_dub_transcripts(id)
                                                    ON DELETE CASCADE,

                                            CONSTRAINT uk_anime_dub_transcript_words_index
                                                UNIQUE (transcript_id, word_index)
);

CREATE INDEX idx_anime_dub_transcript_words_transcript_id
    ON anime_dub_transcript_words(transcript_id);

CREATE INDEX idx_anime_dub_transcript_words_time
    ON anime_dub_transcript_words(transcript_id, start_time_seconds, end_time_seconds);
