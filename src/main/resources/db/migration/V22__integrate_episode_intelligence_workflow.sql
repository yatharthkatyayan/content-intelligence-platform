ALTER TABLE anime_episode_workflows
    ADD COLUMN intelligence_completed_at TIMESTAMPTZ,
    ADD COLUMN gemini_source_fingerprint VARCHAR(128),
    ADD COLUMN gemini_file_name VARCHAR(255),
    ADD COLUMN gemini_video_uri TEXT,
    ADD COLUMN gemini_mime_type VARCHAR(100),
    ADD COLUMN gemini_asset_uploaded_at TIMESTAMPTZ,
    ADD COLUMN gemini_file_expires_at TIMESTAMPTZ;

