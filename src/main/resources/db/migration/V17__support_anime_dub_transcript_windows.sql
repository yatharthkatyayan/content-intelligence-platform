ALTER TABLE anime_dub_transcripts
DROP CONSTRAINT IF EXISTS uk_anime_dub_transcripts_source_content;

ALTER TABLE anime_dub_transcripts
    ADD COLUMN window_start_time_seconds DOUBLE PRECISION,
    ADD COLUMN window_end_time_seconds DOUBLE PRECISION;

ALTER TABLE anime_dub_transcripts
    ADD CONSTRAINT ck_anime_dub_transcripts_window
        CHECK (
            (window_start_time_seconds IS NULL AND window_end_time_seconds IS NULL)
                OR
            (
                window_start_time_seconds IS NOT NULL
                    AND window_end_time_seconds IS NOT NULL
                    AND window_start_time_seconds >= 0
                    AND window_end_time_seconds > window_start_time_seconds
                )
            );

CREATE INDEX idx_anime_dub_transcripts_cache_window
    ON anime_dub_transcripts(
                             source_content_id,
                             source_fingerprint,
                             config_fingerprint,
                             window_start_time_seconds,
                             window_end_time_seconds
        );

CREATE UNIQUE INDEX uk_anime_dub_transcripts_exact_window
    ON anime_dub_transcripts(
                             source_content_id,
                             source_fingerprint,
                             config_fingerprint,
                             window_start_time_seconds,
                             window_end_time_seconds
        )
    WHERE window_start_time_seconds IS NOT NULL
      AND window_end_time_seconds IS NOT NULL;
