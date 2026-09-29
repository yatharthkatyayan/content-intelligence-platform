CREATE TABLE anime_dub_transcript_word_corrections (
    id BIGSERIAL PRIMARY KEY,
    source_content_id BIGINT NOT NULL,
    source_fingerprint VARCHAR(128) NOT NULL,
    config_fingerprint VARCHAR(128) NOT NULL,
    start_time_seconds DOUBLE PRECISION NOT NULL,
    end_time_seconds DOUBLE PRECISION NOT NULL,
    original_text VARCHAR(500) NOT NULL,
    corrected_text VARCHAR(500) NOT NULL,
    correction_confidence DOUBLE PRECISION,
    reason TEXT,
    model VARCHAR(120) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_anime_transcript_word_correction_source_content
        FOREIGN KEY (source_content_id)
            REFERENCES source_contents(id)
            ON DELETE CASCADE,

    CONSTRAINT ck_anime_transcript_word_correction_time
        CHECK (
            start_time_seconds >= 0
            AND end_time_seconds > start_time_seconds
        ),

    CONSTRAINT ck_anime_transcript_word_correction_confidence
        CHECK (
            correction_confidence IS NULL
            OR (correction_confidence >= 0.0 AND correction_confidence <= 1.0)
        ),

    CONSTRAINT uk_anime_transcript_word_correction_identity
        UNIQUE (
            source_content_id,
            source_fingerprint,
            config_fingerprint,
            start_time_seconds,
            end_time_seconds
        )
);

CREATE INDEX idx_anime_transcript_word_corrections_source
    ON anime_dub_transcript_word_corrections (
        source_content_id,
        source_fingerprint,
        config_fingerprint,
        start_time_seconds
    );
