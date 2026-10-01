CREATE TABLE anime_dub_transcript_verifications (
    id BIGSERIAL PRIMARY KEY,
    source_content_id BIGINT NOT NULL,
    source_fingerprint VARCHAR(128) NOT NULL,
    config_fingerprint VARCHAR(128) NOT NULL,
    raw_transcript_fingerprint VARCHAR(128) NOT NULL,
    verification_version VARCHAR(80) NOT NULL,
    model VARCHAR(120) NOT NULL,
    status VARCHAR(40) NOT NULL,
    word_count INTEGER NOT NULL,
    span_count INTEGER NOT NULL,
    corrected_span_count INTEGER NOT NULL,
    suppressed_span_count INTEGER NOT NULL,
    ambiguous_span_count INTEGER NOT NULL,
    verified_transcript_fingerprint VARCHAR(128),
    verification_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_anime_dub_transcript_verification_source_content
        FOREIGN KEY (source_content_id)
            REFERENCES source_contents(id)
            ON DELETE CASCADE,

    CONSTRAINT ck_anime_dub_transcript_verification_counts
        CHECK (
            word_count >= 0
            AND span_count >= 0
            AND corrected_span_count >= 0
            AND suppressed_span_count >= 0
            AND ambiguous_span_count >= 0
        ),

    CONSTRAINT ck_anime_dub_transcript_verification_status
        CHECK (status IN ('READY', 'NEEDS_REVIEW')),

    CONSTRAINT uk_anime_dub_transcript_verification_identity
        UNIQUE (
            source_content_id,
            source_fingerprint,
            config_fingerprint,
            raw_transcript_fingerprint,
            verification_version,
            model
        )
);

CREATE INDEX idx_anime_dub_transcript_verifications_source
    ON anime_dub_transcript_verifications(
        source_content_id,
        source_fingerprint,
        config_fingerprint,
        updated_at DESC
    );
