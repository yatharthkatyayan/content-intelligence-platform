ALTER TABLE anime_episode_workflows
    ADD COLUMN IF NOT EXISTS analysis_proxy_completed_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS analysis_proxy_source_fingerprint VARCHAR(128),
    ADD COLUMN IF NOT EXISTS analysis_proxy_config_fingerprint VARCHAR(128),
    ADD COLUMN IF NOT EXISTS analysis_proxy_file_name VARCHAR(255),
    ADD COLUMN IF NOT EXISTS analysis_proxy_duration_seconds DOUBLE PRECISION;

UPDATE anime_episode_workflows
SET stage = 'CAPTION_VALIDATION'
WHERE stage = 'CAPTION_CORRECTION';

UPDATE anime_episode_workflows
SET status = 'WAITING_FOR_CAPTION_VALIDATION'
WHERE status = 'WAITING_FOR_CAPTION_CORRECTION';

UPDATE anime_episode_workflows
SET stage = 'ANALYSIS_PROXY',
    status = 'QUEUED',
    worker_id = NULL,
    next_attempt_at = NULL,
    error_message = NULL,
    completed_at = NULL
WHERE analysis_proxy_completed_at IS NULL
  AND status IN (
      'QUEUED',
      'PROCESSING',
      'WAITING_FOR_CAPTION_VALIDATION',
      'WAITING_FOR_INTELLIGENCE',
      'FAILED',
      'PAUSED'
  )
  AND stage NOT IN (
      'PREPROCESSING_COMPLETED',
      'MOMENT_HOOK_PLANNING',
      'MEDIA_RENDERING',
      'COMPLETED'
  );
