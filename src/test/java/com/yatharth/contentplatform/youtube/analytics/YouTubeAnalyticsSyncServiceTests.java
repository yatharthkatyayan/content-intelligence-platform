package com.yatharth.contentplatform.youtube.analytics;

import org.junit.jupiter.api.Test;
import org.springframework.test.util.ReflectionTestUtils;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

class YouTubeAnalyticsSyncServiceTests {

    @Test
    void syncPersistsHistoricalDeepMetricsAndRealtimeSnapshot() {
        YouTubeChannelCatalogService catalogService =
                mock(YouTubeChannelCatalogService.class);
        YouTubeAnalyticsReportClient client =
                mock(YouTubeAnalyticsReportClient.class);
        YouTubeAnalyticsRepository repository =
                mock(YouTubeAnalyticsRepository.class);
        YouTubeReachReportingService reachService =
                mock(YouTubeReachReportingService.class);

        LocalDate today = LocalDate.now(ZoneOffset.UTC);
        YouTubeChannelVideo video =
                new YouTubeChannelVideo(
                        "video-1",
                        "channel-1",
                        "First Short",
                        today.minusDays(3)
                                .atStartOfDay()
                                .toInstant(ZoneOffset.UTC)
                );

        when(catalogService.loadMine())
                .thenReturn(
                        new YouTubeChannelCatalogService.ChannelCatalog(
                                "channel-1",
                                "Anime Moment Lab",
                                List.of(video)
                        )
                );
        when(catalogService.loadRealtimeStatistics(List.of(video)))
                .thenReturn(
                        Map.of(
                                "video-1",
                                new YouTubeRealtimeStatistics(
                                        "video-1",
                                        123L,
                                        14L,
                                        3L
                                )
                        )
                );

        when(client.query(
                any(LocalDate.class),
                eq(today),
                anyString(),
                eq("day"),
                eq("video==video-1"),
                eq("day")
        )).thenReturn(
                List.of(
                        Map.ofEntries(
                                Map.entry("day", today.minusDays(1).toString()),
                                Map.entry("engagedViews", 80),
                                Map.entry("views", 100),
                                Map.entry("estimatedMinutesWatched", 50.0),
                                Map.entry("averageViewDuration", 30.0),
                                Map.entry("averageViewPercentage", 60.0),
                                Map.entry("likes", 10),
                                Map.entry("comments", 2),
                                Map.entry("shares", 1),
                                Map.entry("subscribersGained", 2),
                                Map.entry("subscribersLost", 0)
                        )
                )
        );

        when(client.query(
                any(LocalDate.class),
                eq(today),
                anyString(),
                isNull(),
                eq("video==video-1"),
                isNull()
        )).thenReturn(
                List.of(
                        Map.ofEntries(
                                Map.entry("engagedViews", 80),
                                Map.entry("views", 100),
                                Map.entry("estimatedMinutesWatched", 50.0),
                                Map.entry("averageViewDuration", 30.0),
                                Map.entry("averageViewPercentage", 60.0),
                                Map.entry("likes", 10),
                                Map.entry("comments", 2),
                                Map.entry("shares", 1),
                                Map.entry("subscribersGained", 2),
                                Map.entry("subscribersLost", 0)
                        )
                )
        );

        when(client.query(
                any(LocalDate.class),
                eq(today),
                contains("audienceWatchRatio"),
                eq("elapsedVideoTimeRatio"),
                eq("video==video-1"),
                eq("elapsedVideoTimeRatio")
        )).thenReturn(
                List.of(
                        Map.of(
                                "elapsedVideoTimeRatio", 0.25,
                                "audienceWatchRatio", 0.82,
                                "relativeRetentionPerformance", 0.61
                        )
                )
        );

        when(client.query(
                any(LocalDate.class),
                eq(today),
                contains("estimatedMinutesWatched"),
                eq("insightTrafficSourceType"),
                eq("video==video-1"),
                eq("-views")
        )).thenReturn(
                List.of(
                        Map.of(
                                "insightTrafficSourceType", "SHORTS",
                                "engagedViews", 70,
                                "views", 90,
                                "estimatedMinutesWatched", 44.0
                        )
                )
        );

        when(reachService.syncReach())
                .thenReturn(
                        new YouTubeReachReportingService.ReachSyncResult(
                                "reach-job-1",
                                "channel_reach_basic_a1",
                                "IMPORTED",
                                1,
                                1,
                                1,
                                0,
                                Instant.now(),
                                Instant.now()
                        )
                );

        YouTubeAnalyticsSyncService service =
                new YouTubeAnalyticsSyncService(
                        catalogService,
                        client,
                        repository,
                        reachService
                );
        ReflectionTestUtils.setField(
                service,
                "refreshLookbackDays",
                14
        );

        YouTubeAnalyticsSyncService.SyncResult result =
                service.sync(true);

        assertThat(result.channelId()).isEqualTo("channel-1");
        assertThat(result.videosDiscovered()).isEqualTo(1);
        assertThat(result.dailyRowsUpserted()).isEqualTo(1);
        assertThat(result.snapshotsInserted()).isEqualTo(1);
        assertThat(result.realtimeSnapshotsInserted())
                .isEqualTo(1);
        assertThat(result.retentionPointsStored()).isEqualTo(1);
        assertThat(result.trafficSourcesStored()).isEqualTo(1);
        assertThat(result.reach()).isNotNull();
        assertThat(result.reach().rowsUpserted()).isEqualTo(1);
        assertThat(result.reachError()).isNull();
        assertThat(result.failures()).isEmpty();

        verify(repository).upsertVideo(video);
        verify(repository).insertRealtimeSnapshot(
                any(YouTubeRealtimeStatistics.class),
                any(Instant.class)
        );
        verify(repository).upsertDailyMetrics(
                eq("video-1"),
                eq(today.minusDays(1)),
                any(YouTubeVideoMetrics.class),
                any(Instant.class)
        );
        verify(repository).insertSnapshot(
                eq("video-1"),
                any(YouTubeVideoMetrics.class),
                any(Instant.class)
        );
        verify(repository).replaceRetention(
                eq("video-1"),
                argThat(points -> points.size() == 1),
                any(Instant.class)
        );
        verify(repository).replaceTrafficSources(
                eq("video-1"),
                argThat(sources -> sources.size() == 1),
                any(Instant.class)
        );
        verify(repository).markVideoSynced(
                eq("video-1"),
                any(Instant.class)
        );
        verify(reachService).syncReach();
    }
}
