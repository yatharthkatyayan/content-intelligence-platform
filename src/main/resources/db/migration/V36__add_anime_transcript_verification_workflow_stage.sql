ALTER TABLE anime_episode_workflows
    ADD COLUMN IF NOT EXISTS transcript_verified_at TIMESTAMPTZ;
