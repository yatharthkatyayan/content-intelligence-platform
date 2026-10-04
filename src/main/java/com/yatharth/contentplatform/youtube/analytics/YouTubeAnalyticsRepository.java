package com.yatharth.contentplatform.youtube.analytics;

import lombok.RequiredArgsConstructor;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Transactional;

import java.sql.Date;
import java.sql.Timestamp;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.Optional;

@Repository
@RequiredArgsConstructor
public class YouTubeAnalyticsRepository {

    private final JdbcTemplate jdbcTemplate;

    public void upsertVideo(YouTubeChannelVideo video) {
        jdbcTemplate.update(
                """
                INSERT INTO youtube_channel_videos (
                    video_id,
                    channel_id,
                    title,
                    published_at,
                    discovered_at,
                    last_synced_at
                ) VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, NULL)
                ON CONFLICT (video_id) DO UPDATE SET
                    channel_id = EXCLUDED.channel_id,
                    title = EXCLUDED.title,
                    published_at = COALESCE(
                        EXCLUDED.published_at,
                        youtube_channel_videos.published_at
                    )
                """,
                video.videoId(),
                video.channelId(),
                video.title(),
                timestamp(video.publishedAt())
        );
    }

    public void markVideoSynced(
            String videoId,
            Instant syncedAt
    ) {
        jdbcTemplate.update(
                """
                UPDATE youtube_channel_videos
                SET last_synced_at = ?
                WHERE video_id = ?
                """,
                Timestamp.from(syncedAt),
                videoId
        );
    }

    public void upsertDailyMetrics(
            String videoId,
            LocalDate metricDate,
            YouTubeVideoMetrics metrics,
            Instant syncedAt
    ) {
        jdbcTemplate.update(
                """
                INSERT INTO youtube_video_daily_metrics (
                    video_id,
                    metric_date,
                    engaged_views,
                    views,
                    estimated_minutes_watched,
                    average_view_duration_seconds,
                    average_view_percentage,
                    likes,
                    comments,
                    shares,
                    subscribers_gained,
                    subscribers_lost,
                    synced_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT (video_id, metric_date) DO UPDATE SET
                    engaged_views = EXCLUDED.engaged_views,
                    views = EXCLUDED.views,
                    estimated_minutes_watched =
                        EXCLUDED.estimated_minutes_watched,
                    average_view_duration_seconds =
                        EXCLUDED.average_view_duration_seconds,
                    average_view_percentage =
                        EXCLUDED.average_view_percentage,
                    likes = EXCLUDED.likes,
                    comments = EXCLUDED.comments,
                    shares = EXCLUDED.shares,
                    subscribers_gained = EXCLUDED.subscribers_gained,
                    subscribers_lost = EXCLUDED.subscribers_lost,
                    synced_at = EXCLUDED.synced_at
                """,
                videoId,
                Date.valueOf(metricDate),
                metrics.engagedViews(),
                metrics.views(),
                metrics.estimatedMinutesWatched(),
                metrics.averageViewDurationSeconds(),
                metrics.averageViewPercentage(),
                metrics.likes(),
                metrics.comments(),
                metrics.shares(),
                metrics.subscribersGained(),
                metrics.subscribersLost(),
                Timestamp.from(syncedAt)
        );
    }

    public void insertRealtimeSnapshot(
            YouTubeRealtimeStatistics statistics,
            Instant capturedAt
    ) {
        jdbcTemplate.update(
                """
                INSERT INTO youtube_video_realtime_snapshots (
                    video_id,
                    captured_at,
                    views,
                    likes,
                    comments
                ) VALUES (?, ?, ?, ?, ?)
                """,
                statistics.videoId(),
                Timestamp.from(capturedAt),
                statistics.views(),
                statistics.likes(),
                statistics.comments()
        );
    }

    public void insertSnapshot(
            String videoId,
            YouTubeVideoMetrics metrics,
            Instant capturedAt
    ) {
        jdbcTemplate.update(
                """
                INSERT INTO youtube_video_performance_snapshots (
                    video_id,
                    captured_at,
                    engaged_views,
                    views,
                    estimated_minutes_watched,
                    average_view_duration_seconds,
                    average_view_percentage,
                    likes,
                    comments,
                    shares,
                    subscribers_gained,
                    subscribers_lost
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                videoId,
                Timestamp.from(capturedAt),
                metrics.engagedViews(),
                metrics.views(),
                metrics.estimatedMinutesWatched(),
                metrics.averageViewDurationSeconds(),
                metrics.averageViewPercentage(),
                metrics.likes(),
                metrics.comments(),
                metrics.shares(),
                metrics.subscribersGained(),
                metrics.subscribersLost()
        );
    }

    @Transactional
    public void replaceRetention(
            String videoId,
            List<YouTubeRetentionPoint> points,
            Instant syncedAt
    ) {
        jdbcTemplate.update(
                """
                DELETE FROM youtube_video_retention_points
                WHERE video_id = ?
                """,
                videoId
        );

        for (YouTubeRetentionPoint point : points) {
            jdbcTemplate.update(
                    """
                    INSERT INTO youtube_video_retention_points (
                        video_id,
                        elapsed_video_time_ratio,
                        audience_watch_ratio,
                        relative_retention_performance,
                        synced_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    videoId,
                    point.elapsedVideoTimeRatio(),
                    point.audienceWatchRatio(),
                    point.relativeRetentionPerformance(),
                    Timestamp.from(syncedAt)
            );
        }
    }

    @Transactional
    public void replaceTrafficSources(
            String videoId,
            List<YouTubeTrafficSourceMetric> sources,
            Instant syncedAt
    ) {
        jdbcTemplate.update(
                """
                DELETE FROM youtube_video_traffic_sources
                WHERE video_id = ?
                """,
                videoId
        );

        for (YouTubeTrafficSourceMetric source : sources) {
            jdbcTemplate.update(
                    """
                    INSERT INTO youtube_video_traffic_sources (
                        video_id,
                        traffic_source_type,
                        engaged_views,
                        views,
                        estimated_minutes_watched,
                        synced_at
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    videoId,
                    source.trafficSourceType(),
                    source.engagedViews(),
                    source.views(),
                    source.estimatedMinutesWatched(),
                    Timestamp.from(syncedAt)
            );
        }
    }

    public Map<String, Object> channelSummary(int days) {
        return jdbcTemplate.queryForMap(
                """
                SELECT
                    COUNT(DISTINCT v.video_id) AS videos,
                    COALESCE(SUM(d.engaged_views), 0) AS engaged_views,
                    COALESCE(SUM(d.views), 0) AS views,
                    COALESCE(SUM(d.estimated_minutes_watched), 0)
                        AS estimated_minutes_watched,
                    CASE
                        WHEN COALESCE(SUM(d.views), 0) = 0 THEN 0
                        ELSE SUM(
                            d.average_view_duration_seconds * d.views
                        ) / SUM(d.views)
                    END AS average_view_duration_seconds,
                    CASE
                        WHEN COALESCE(SUM(d.views), 0) = 0 THEN 0
                        ELSE SUM(
                            d.average_view_percentage * d.views
                        ) / SUM(d.views)
                    END AS average_view_percentage,
                    COALESCE(SUM(d.likes), 0) AS likes,
                    COALESCE(SUM(d.comments), 0) AS comments,
                    COALESCE(SUM(d.shares), 0) AS shares,
                    COALESCE(SUM(d.subscribers_gained), 0)
                        AS subscribers_gained,
                    COALESCE(SUM(d.subscribers_lost), 0)
                        AS subscribers_lost,
                    MAX(v.last_synced_at) AS last_synced_at
                FROM youtube_channel_videos v
                LEFT JOIN youtube_video_daily_metrics d
                    ON d.video_id = v.video_id
                    AND d.metric_date >= CURRENT_DATE - ?
                """,
                Math.max(1, days)
        );
    }

    public List<Map<String, Object>> videoSummaries(int days) {
        return jdbcTemplate.queryForList(
                """
                SELECT
                    v.video_id,
                    v.title,
                    v.published_at,
                    v.last_synced_at,
                    COALESCE(SUM(d.engaged_views), 0) AS engaged_views,
                    COALESCE(SUM(d.views), 0) AS views,
                    COALESCE(SUM(d.estimated_minutes_watched), 0)
                        AS estimated_minutes_watched,
                    CASE
                        WHEN COALESCE(SUM(d.views), 0) = 0 THEN 0
                        ELSE SUM(
                            d.average_view_duration_seconds * d.views
                        ) / SUM(d.views)
                    END AS average_view_duration_seconds,
                    CASE
                        WHEN COALESCE(SUM(d.views), 0) = 0 THEN 0
                        ELSE SUM(
                            d.average_view_percentage * d.views
                        ) / SUM(d.views)
                    END AS average_view_percentage,
                    COALESCE(SUM(d.likes), 0) AS likes,
                    COALESCE(SUM(d.comments), 0) AS comments,
                    COALESCE(SUM(d.shares), 0) AS shares,
                    COALESCE(SUM(d.subscribers_gained), 0)
                        AS subscribers_gained,
                    COALESCE(SUM(d.subscribers_lost), 0)
                        AS subscribers_lost
                FROM youtube_channel_videos v
                LEFT JOIN youtube_video_daily_metrics d
                    ON d.video_id = v.video_id
                    AND d.metric_date >= CURRENT_DATE - ?
                GROUP BY
                    v.video_id,
                    v.title,
                    v.published_at,
                    v.last_synced_at
                ORDER BY v.published_at DESC NULLS LAST, v.video_id
                """,
                Math.max(1, days)
        );
    }

    public Optional<Map<String, Object>> videoSummary(
            String videoId,
            int days
    ) {
        List<Map<String, Object>> rows =
                jdbcTemplate.queryForList(
                        """
                        SELECT
                            v.video_id,
                            v.title,
                            v.published_at,
                            v.last_synced_at,
                            COALESCE(SUM(d.engaged_views), 0)
                                AS engaged_views,
                            COALESCE(SUM(d.views), 0) AS views,
                            COALESCE(SUM(d.estimated_minutes_watched), 0)
                                AS estimated_minutes_watched,
                            CASE
                                WHEN COALESCE(SUM(d.views), 0) = 0 THEN 0
                                ELSE SUM(
                                    d.average_view_duration_seconds * d.views
                                ) / SUM(d.views)
                            END AS average_view_duration_seconds,
                            CASE
                                WHEN COALESCE(SUM(d.views), 0) = 0 THEN 0
                                ELSE SUM(
                                    d.average_view_percentage * d.views
                                ) / SUM(d.views)
                            END AS average_view_percentage,
                            COALESCE(SUM(d.likes), 0) AS likes,
                            COALESCE(SUM(d.comments), 0) AS comments,
                            COALESCE(SUM(d.shares), 0) AS shares,
                            COALESCE(SUM(d.subscribers_gained), 0)
                                AS subscribers_gained,
                            COALESCE(SUM(d.subscribers_lost), 0)
                                AS subscribers_lost
                        FROM youtube_channel_videos v
                        LEFT JOIN youtube_video_daily_metrics d
                            ON d.video_id = v.video_id
                            AND d.metric_date >= CURRENT_DATE - ?
                        WHERE v.video_id = ?
                        GROUP BY
                            v.video_id,
                            v.title,
                            v.published_at,
                            v.last_synced_at
                        """,
                        Math.max(1, days),
                        videoId
                );

        return rows.stream().findFirst();
    }

    public List<Map<String, Object>> dailyMetrics(
            String videoId,
            int days
    ) {
        return jdbcTemplate.queryForList(
                """
                SELECT
                    metric_date,
                    engaged_views,
                    views,
                    estimated_minutes_watched,
                    average_view_duration_seconds,
                    average_view_percentage,
                    likes,
                    comments,
                    shares,
                    subscribers_gained,
                    subscribers_lost,
                    synced_at
                FROM youtube_video_daily_metrics
                WHERE video_id = ?
                  AND metric_date >= CURRENT_DATE - ?
                ORDER BY metric_date ASC
                """,
                videoId,
                Math.max(1, days)
        );
    }

    public List<Map<String, Object>> retention(
            String videoId
    ) {
        return jdbcTemplate.queryForList(
                """
                SELECT
                    elapsed_video_time_ratio,
                    audience_watch_ratio,
                    relative_retention_performance,
                    synced_at
                FROM youtube_video_retention_points
                WHERE video_id = ?
                ORDER BY elapsed_video_time_ratio ASC
                """,
                videoId
        );
    }

    public List<Map<String, Object>> trafficSources(
            String videoId
    ) {
        return jdbcTemplate.queryForList(
                """
                SELECT
                    traffic_source_type,
                    engaged_views,
                    views,
                    estimated_minutes_watched,
                    synced_at
                FROM youtube_video_traffic_sources
                WHERE video_id = ?
                ORDER BY views DESC, traffic_source_type
                """,
                videoId
        );
    }

    public List<Map<String, Object>> realtimeSnapshots(
            String videoId,
            int limit
    ) {
        return jdbcTemplate.queryForList(
                """
                SELECT
                    captured_at,
                    views,
                    likes,
                    comments
                FROM youtube_video_realtime_snapshots
                WHERE video_id = ?
                ORDER BY captured_at DESC
                LIMIT ?
                """,
                videoId,
                Math.max(1, Math.min(limit, 500))
        );
    }

    public List<Map<String, Object>> snapshots(
            String videoId,
            int limit
    ) {
        return jdbcTemplate.queryForList(
                """
                SELECT
                    captured_at,
                    engaged_views,
                    views,
                    estimated_minutes_watched,
                    average_view_duration_seconds,
                    average_view_percentage,
                    likes,
                    comments,
                    shares,
                    subscribers_gained,
                    subscribers_lost
                FROM youtube_video_performance_snapshots
                WHERE video_id = ?
                ORDER BY captured_at DESC
                LIMIT ?
                """,
                videoId,
                Math.max(1, Math.min(limit, 500))
        );
    }

    private Timestamp timestamp(Instant instant) {
        return instant == null
                ? null
                : Timestamp.from(instant);
    }
}
