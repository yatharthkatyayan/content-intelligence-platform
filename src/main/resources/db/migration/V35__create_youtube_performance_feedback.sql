CREATE TABLE youtube_channel_videos (
    video_id VARCHAR(32) PRIMARY KEY,
    channel_id VARCHAR(64) NOT NULL,
    title TEXT NOT NULL,
    published_at TIMESTAMPTZ,
    discovered_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_synced_at TIMESTAMPTZ
);

CREATE INDEX idx_youtube_channel_videos_published
    ON youtube_channel_videos (published_at DESC);

CREATE TABLE youtube_video_daily_metrics (
    id BIGSERIAL PRIMARY KEY,
    video_id VARCHAR(32) NOT NULL,
    metric_date DATE NOT NULL,
    engaged_views BIGINT NOT NULL DEFAULT 0,
    views BIGINT NOT NULL DEFAULT 0,
    estimated_minutes_watched DOUBLE PRECISION NOT NULL DEFAULT 0,
    average_view_duration_seconds DOUBLE PRECISION NOT NULL DEFAULT 0,
    average_view_percentage DOUBLE PRECISION NOT NULL DEFAULT 0,
    likes BIGINT NOT NULL DEFAULT 0,
    comments BIGINT NOT NULL DEFAULT 0,
    shares BIGINT NOT NULL DEFAULT 0,
    subscribers_gained BIGINT NOT NULL DEFAULT 0,
    subscribers_lost BIGINT NOT NULL DEFAULT 0,
    synced_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_youtube_daily_metrics_video
        FOREIGN KEY (video_id)
        REFERENCES youtube_channel_videos(video_id)
        ON DELETE CASCADE,
    CONSTRAINT uq_youtube_daily_metrics_video_date
        UNIQUE (video_id, metric_date)
);

CREATE INDEX idx_youtube_daily_metrics_date
    ON youtube_video_daily_metrics (metric_date DESC, video_id);

CREATE TABLE youtube_video_performance_snapshots (
    id BIGSERIAL PRIMARY KEY,
    video_id VARCHAR(32) NOT NULL,
    captured_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    engaged_views BIGINT NOT NULL DEFAULT 0,
    views BIGINT NOT NULL DEFAULT 0,
    estimated_minutes_watched DOUBLE PRECISION NOT NULL DEFAULT 0,
    average_view_duration_seconds DOUBLE PRECISION NOT NULL DEFAULT 0,
    average_view_percentage DOUBLE PRECISION NOT NULL DEFAULT 0,
    likes BIGINT NOT NULL DEFAULT 0,
    comments BIGINT NOT NULL DEFAULT 0,
    shares BIGINT NOT NULL DEFAULT 0,
    subscribers_gained BIGINT NOT NULL DEFAULT 0,
    subscribers_lost BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT fk_youtube_performance_snapshots_video
        FOREIGN KEY (video_id)
        REFERENCES youtube_channel_videos(video_id)
        ON DELETE CASCADE
);

CREATE INDEX idx_youtube_performance_snapshots_video_time
    ON youtube_video_performance_snapshots (video_id, captured_at DESC);

CREATE TABLE youtube_reporting_jobs (
    report_type_id VARCHAR(128) PRIMARY KEY,
    job_id VARCHAR(128) NOT NULL UNIQUE,
    job_name VARCHAR(255),
    created_at TIMESTAMPTZ,
    last_checked_at TIMESTAMPTZ
);

CREATE TABLE youtube_reporting_processed_reports (
    report_id VARCHAR(128) PRIMARY KEY,
    job_id VARCHAR(128) NOT NULL,
    start_time TIMESTAMPTZ,
    end_time TIMESTAMPTZ,
    create_time TIMESTAMPTZ,
    processed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_youtube_reporting_reports_job_time
    ON youtube_reporting_processed_reports (
        job_id,
        create_time DESC
    );

CREATE TABLE youtube_video_reach_daily_metrics (
    id BIGSERIAL PRIMARY KEY,
    video_id VARCHAR(32) NOT NULL,
    metric_date DATE NOT NULL,
    thumbnail_impressions BIGINT NOT NULL DEFAULT 0,
    thumbnail_impressions_ctr DOUBLE PRECISION NOT NULL DEFAULT 0,
    synced_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_youtube_reach_video
        FOREIGN KEY (video_id)
        REFERENCES youtube_channel_videos(video_id)
        ON DELETE CASCADE,
    CONSTRAINT uq_youtube_reach_video_date
        UNIQUE (video_id, metric_date)
);

CREATE INDEX idx_youtube_reach_metrics_date
    ON youtube_video_reach_daily_metrics (
        metric_date DESC,
        video_id
    );

CREATE TABLE youtube_video_realtime_snapshots (
    id BIGSERIAL PRIMARY KEY,
    video_id VARCHAR(32) NOT NULL,
    captured_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    views BIGINT NOT NULL DEFAULT 0,
    likes BIGINT NOT NULL DEFAULT 0,
    comments BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT fk_youtube_realtime_snapshots_video
        FOREIGN KEY (video_id)
        REFERENCES youtube_channel_videos(video_id)
        ON DELETE CASCADE
);

CREATE INDEX idx_youtube_realtime_snapshots_video_time
    ON youtube_video_realtime_snapshots (video_id, captured_at DESC);

CREATE TABLE youtube_video_retention_points (
    id BIGSERIAL PRIMARY KEY,
    video_id VARCHAR(32) NOT NULL,
    elapsed_video_time_ratio DOUBLE PRECISION NOT NULL,
    audience_watch_ratio DOUBLE PRECISION,
    relative_retention_performance DOUBLE PRECISION,
    synced_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_youtube_retention_video
        FOREIGN KEY (video_id)
        REFERENCES youtube_channel_videos(video_id)
        ON DELETE CASCADE,
    CONSTRAINT uq_youtube_retention_video_ratio
        UNIQUE (video_id, elapsed_video_time_ratio)
);

CREATE INDEX idx_youtube_retention_video_ratio
    ON youtube_video_retention_points (
        video_id,
        elapsed_video_time_ratio
    );

CREATE TABLE youtube_video_traffic_sources (
    id BIGSERIAL PRIMARY KEY,
    video_id VARCHAR(32) NOT NULL,
    traffic_source_type VARCHAR(128) NOT NULL,
    engaged_views BIGINT NOT NULL DEFAULT 0,
    views BIGINT NOT NULL DEFAULT 0,
    estimated_minutes_watched DOUBLE PRECISION NOT NULL DEFAULT 0,
    synced_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_youtube_traffic_source_video
        FOREIGN KEY (video_id)
        REFERENCES youtube_channel_videos(video_id)
        ON DELETE CASCADE,
    CONSTRAINT uq_youtube_traffic_source_video_type
        UNIQUE (video_id, traffic_source_type)
);

CREATE INDEX idx_youtube_traffic_source_video
    ON youtube_video_traffic_sources (video_id, views DESC);
