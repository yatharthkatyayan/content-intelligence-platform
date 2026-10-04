package com.yatharth.contentplatform.youtube.analytics;

import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.time.LocalDate;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

class YouTubeReachReportingServiceTests {

    @Test
    void importsReachCsvAndPersistsImpressionsAndCtr() {
        YouTubeReportingClient reportingClient =
                mock(YouTubeReportingClient.class);
        YouTubeAnalyticsRepository repository =
                mock(YouTubeAnalyticsRepository.class);

        var job =
                new YouTubeReportingClient.ReportingJob(
                        "job-1",
                        "channel_reach_basic_a1",
                        "Content Platform Reach Basic",
                        "2026-10-04T12:00:00Z",
                        null
                );

        var report =
                new YouTubeReportingClient.ReportingReport(
                        "report-1",
                        "job-1",
                        "2026-10-03T08:00:00Z",
                        "2026-10-04T08:00:00Z",
                        "2026-10-04T12:30:00Z",
                        null,
                        "https://example.test/report.csv"
                );

        when(reportingClient.ensureReachJob())
                .thenReturn(job);
        when(reportingClient.listReports("job-1"))
                .thenReturn(List.of(report));
        when(repository.reportingReportProcessed("report-1"))
                .thenReturn(false);
        when(repository.videoExists("video-1"))
                .thenReturn(true);
        when(reportingClient.downloadReport(
                "https://example.test/report.csv"
        )).thenReturn(
                "date,channel_id,video_id,"
                        + "video_thumbnail_impressions,"
                        + "video_thumbnail_impressions_ctr\n"
                        + "20261003,channel-1,video-1,1200,0.075\n"
        );

        YouTubeReachReportingService service =
                new YouTubeReachReportingService(
                        reportingClient,
                        repository
                );

        var result = service.syncReach();

        assertThat(result.status()).isEqualTo("IMPORTED");
        assertThat(result.reportsProcessed()).isEqualTo(1);
        assertThat(result.rowsUpserted()).isEqualTo(1);
        assertThat(result.unknownVideoRowsSkipped()).isZero();

        verify(repository).upsertReportingJob(
                eq(job),
                any(Instant.class)
        );
        verify(repository).upsertReachDaily(
                eq("video-1"),
                eq(LocalDate.of(2026, 10, 3)),
                eq(1200L),
                eq(0.075),
                any(Instant.class)
        );
        verify(repository).markReportingReportProcessed(
                eq(report),
                any(Instant.class)
        );
    }

    @Test
    void unknownVideosAreSkippedWithoutBreakingReportImport() {
        YouTubeReportingClient reportingClient =
                mock(YouTubeReportingClient.class);
        YouTubeAnalyticsRepository repository =
                mock(YouTubeAnalyticsRepository.class);

        var job =
                new YouTubeReportingClient.ReportingJob(
                        "job-1",
                        "channel_reach_basic_a1",
                        "Reach",
                        "2026-10-04T12:00:00Z",
                        null
                );
        var report =
                new YouTubeReportingClient.ReportingReport(
                        "report-1",
                        "job-1",
                        null,
                        null,
                        "2026-10-04T12:30:00Z",
                        null,
                        "https://example.test/report.csv"
                );

        when(reportingClient.ensureReachJob())
                .thenReturn(job);
        when(reportingClient.listReports("job-1"))
                .thenReturn(List.of(report));
        when(reportingClient.downloadReport(anyString()))
                .thenReturn(
                        "date,channel_id,video_id,"
                                + "video_thumbnail_impressions,"
                                + "video_thumbnail_impressions_ctr\n"
                                + "2026-10-03,channel-1,deleted-video,25,0.04\n"
                );
        when(repository.videoExists("deleted-video"))
                .thenReturn(false);

        YouTubeReachReportingService service =
                new YouTubeReachReportingService(
                        reportingClient,
                        repository
                );

        var result = service.syncReach();

        assertThat(result.rowsUpserted()).isZero();
        assertThat(result.unknownVideoRowsSkipped()).isEqualTo(1);
        verify(repository, never()).upsertReachDaily(
                anyString(),
                any(LocalDate.class),
                anyLong(),
                anyDouble(),
                any(Instant.class)
        );
        verify(repository).markReportingReportProcessed(
                eq(report),
                any(Instant.class)
        );
    }
}
