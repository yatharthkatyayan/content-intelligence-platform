package com.yatharth.contentplatform.youtube.analytics;

import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class YouTubeAnalyticsSyncService {

    private static final String PERFORMANCE_METRICS =
            "engagedViews,views,estimatedMinutesWatched,"
                    + "averageViewDuration,averageViewPercentage,"
                    + "likes,comments,shares,"
                    + "subscribersGained,subscribersLost";

    private final YouTubeChannelCatalogService channelCatalogService;
    private final YouTubeAnalyticsReportClient analyticsClient;
    private final YouTubeAnalyticsRepository analyticsRepository;
    private final YouTubeReachReportingService reachReportingService;

    @Value("${youtube.analytics.refresh-lookback-days:14}")
    private int refreshLookbackDays;

    public SyncResult sync(boolean backfill) {
        Instant startedAt = Instant.now();
        LocalDate today = LocalDate.now(ZoneOffset.UTC);

        YouTubeChannelCatalogService.ChannelCatalog catalog =
                channelCatalogService.loadMine();

        int dailyRows = 0;
        int retentionPoints = 0;
        int trafficSources = 0;
        int snapshots = 0;
        int realtimeSnapshots = 0;

        Map<String, YouTubeRealtimeStatistics> realtime =
                channelCatalogService.loadRealtimeStatistics(
                        catalog.videos()
                );

        Map<String, String> failures = new LinkedHashMap<>();

        for (YouTubeChannelVideo video : catalog.videos()) {
            analyticsRepository.upsertVideo(video);

            YouTubeRealtimeStatistics realtimeStatistics =
                    realtime.get(video.videoId());
            if (realtimeStatistics != null) {
                analyticsRepository.insertRealtimeSnapshot(
                        realtimeStatistics,
                        Instant.now()
                );
                realtimeSnapshots++;
            }

            try {
                LocalDate publishedDate =
                        video.publishedAt() == null
                                ? today.minusYears(10)
                                : video.publishedAt()
                                        .atZone(ZoneOffset.UTC)
                                        .toLocalDate();

                LocalDate dailyStart =
                        backfill
                                ? publishedDate
                                : latest(
                                        publishedDate,
                                        today.minusDays(
                                                Math.max(
                                                        1,
                                                        refreshLookbackDays
                                                )
                                        )
                                );

                Instant syncedAt = Instant.now();

                List<Map<String, Object>> daily =
                        analyticsClient.query(
                                dailyStart,
                                today,
                                PERFORMANCE_METRICS,
                                "day",
                                "video==" + video.videoId(),
                                "day"
                        );

                for (Map<String, Object> row : daily) {
                    Object day = row.get("day");
                    if (day == null) {
                        continue;
                    }

                    analyticsRepository.upsertDailyMetrics(
                            video.videoId(),
                            LocalDate.parse(day.toString()),
                            YouTubeVideoMetrics.from(row),
                            syncedAt
                    );
                    dailyRows++;
                }

                List<Map<String, Object>> totals =
                        analyticsClient.query(
                                publishedDate,
                                today,
                                PERFORMANCE_METRICS,
                                null,
                                "video==" + video.videoId(),
                                null
                        );

                YouTubeVideoMetrics lifetime =
                        totals.isEmpty()
                                ? new YouTubeVideoMetrics(
                                        0L,
                                        0L,
                                        0.0,
                                        0.0,
                                        0.0,
                                        0L,
                                        0L,
                                        0L,
                                        0L,
                                        0L
                                )
                                : YouTubeVideoMetrics.from(
                                        totals.getFirst()
                                );

                analyticsRepository.insertSnapshot(
                        video.videoId(),
                        lifetime,
                        syncedAt
                );
                snapshots++;

                List<YouTubeRetentionPoint> retention =
                        parseRetention(
                                analyticsClient.query(
                                        publishedDate,
                                        today,
                                        "audienceWatchRatio,"
                                                + "relativeRetentionPerformance",
                                        "elapsedVideoTimeRatio",
                                        "video==" + video.videoId(),
                                        "elapsedVideoTimeRatio"
                                )
                        );

                analyticsRepository.replaceRetention(
                        video.videoId(),
                        retention,
                        syncedAt
                );
                retentionPoints += retention.size();

                List<YouTubeTrafficSourceMetric> traffic =
                        parseTrafficSources(
                                analyticsClient.query(
                                        publishedDate,
                                        today,
                                        "engagedViews,views,"
                                                + "estimatedMinutesWatched",
                                        "insightTrafficSourceType",
                                        "video==" + video.videoId(),
                                        "-views"
                                )
                        );

                analyticsRepository.replaceTrafficSources(
                        video.videoId(),
                        traffic,
                        syncedAt
                );
                trafficSources += traffic.size();

                analyticsRepository.markVideoSynced(
                        video.videoId(),
                        syncedAt
                );
            } catch (RuntimeException exception) {
                failures.put(
                        video.videoId(),
                        rootMessage(exception)
                );
            }
        }

        YouTubeReachReportingService.ReachSyncResult reachResult = null;
        String reachError = null;

        try {
            reachResult = reachReportingService.syncReach();
        } catch (RuntimeException exception) {
            reachError = rootMessage(exception);
        }

        return new SyncResult(
                catalog.channelId(),
                catalog.channelTitle(),
                backfill,
                catalog.videos().size(),
                dailyRows,
                snapshots,
                realtimeSnapshots,
                retentionPoints,
                trafficSources,
                reachResult,
                reachError,
                Map.copyOf(failures),
                startedAt,
                Instant.now()
        );
    }

    private List<YouTubeRetentionPoint> parseRetention(
            List<Map<String, Object>> rows
    ) {
        List<YouTubeRetentionPoint> points = new ArrayList<>();

        for (Map<String, Object> row : rows) {
            Object elapsed = row.get("elapsedVideoTimeRatio");
            if (elapsed == null) {
                continue;
            }

            points.add(
                    new YouTubeRetentionPoint(
                            YouTubeVideoMetrics.doubleValue(elapsed),
                            nullableDouble(
                                    row.get("audienceWatchRatio")
                            ),
                            nullableDouble(
                                    row.get(
                                            "relativeRetentionPerformance"
                                    )
                            )
                    )
            );
        }

        return List.copyOf(points);
    }

    private List<YouTubeTrafficSourceMetric> parseTrafficSources(
            List<Map<String, Object>> rows
    ) {
        List<YouTubeTrafficSourceMetric> sources = new ArrayList<>();

        for (Map<String, Object> row : rows) {
            Object sourceType =
                    row.get("insightTrafficSourceType");

            if (sourceType == null) {
                continue;
            }

            sources.add(
                    new YouTubeTrafficSourceMetric(
                            sourceType.toString(),
                            YouTubeVideoMetrics.longValue(
                                    row.get("engagedViews")
                            ),
                            YouTubeVideoMetrics.longValue(
                                    row.get("views")
                            ),
                            YouTubeVideoMetrics.doubleValue(
                                    row.get("estimatedMinutesWatched")
                            )
                    )
            );
        }

        return List.copyOf(sources);
    }

    private Double nullableDouble(Object value) {
        if (value == null) {
            return null;
        }
        return YouTubeVideoMetrics.doubleValue(value);
    }

    private LocalDate latest(
            LocalDate first,
            LocalDate second
    ) {
        return first.isAfter(second)
                ? first
                : second;
    }

    private String rootMessage(Throwable throwable) {
        Throwable current = throwable;

        while (current.getCause() != null
                && current.getCause() != current) {
            current = current.getCause();
        }

        String message = current.getMessage();
        return message == null || message.isBlank()
                ? current.getClass().getSimpleName()
                : message;
    }

    public record SyncResult(
            String channelId,
            String channelTitle,
            boolean backfill,
            int videosDiscovered,
            int dailyRowsUpserted,
            int snapshotsInserted,
            int realtimeSnapshotsInserted,
            int retentionPointsStored,
            int trafficSourcesStored,
            YouTubeReachReportingService.ReachSyncResult reach,
            String reachError,
            Map<String, String> failures,
            Instant startedAt,
            Instant completedAt
    ) {
    }
}
