package com.yatharth.contentplatform.youtube.analytics;

import com.yatharth.contentplatform.youtube.auth.YouTubeOAuthService;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

import java.net.URI;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

@Component
public class YouTubeReportingClient {

    static final String REACH_REPORT_TYPE =
            "channel_reach_basic_a1";

    private static final String BASE_URL =
            "https://youtubereporting.googleapis.com";

    private final YouTubeOAuthService youTubeOAuthService;
    private final RestClient restClient;

    public YouTubeReportingClient(
            YouTubeOAuthService youTubeOAuthService
    ) {
        this.youTubeOAuthService = youTubeOAuthService;
        this.restClient = RestClient.builder()
                .baseUrl(BASE_URL)
                .build();
    }

    public ReportingJob ensureReachJob() {
        String accessToken =
                youTubeOAuthService.getAuthorizedAccessToken();

        List<ReportingJob> jobs =
                listJobs(accessToken);

        for (ReportingJob job : jobs) {
            if (REACH_REPORT_TYPE.equals(job.reportTypeId())) {
                return job;
            }
        }

        Map<String, String> body =
                Map.of(
                        "reportTypeId",
                        REACH_REPORT_TYPE,
                        "name",
                        "Content Platform Reach Basic"
                );

        ReportingJob created =
                restClient.post()
                        .uri("/v1/jobs")
                        .headers(headers ->
                                headers.setBearerAuth(accessToken)
                        )
                        .body(body)
                        .retrieve()
                        .body(ReportingJob.class);

        if (created == null
                || created.id() == null
                || created.id().isBlank()) {
            throw new IllegalStateException(
                    "YouTube Reporting job creation returned no job ID"
            );
        }

        return created;
    }

    public List<ReportingReport> listReports(
            String jobId
    ) {
        String accessToken =
                youTubeOAuthService.getAuthorizedAccessToken();

        List<ReportingReport> reports = new ArrayList<>();
        String pageToken = null;

        do {
            String token = pageToken;

            ReportsResponse response =
                    restClient.get()
                            .uri(uriBuilder -> {
                                var builder =
                                        uriBuilder.path(
                                                "/v1/jobs/{jobId}/reports"
                                        );

                                if (token != null
                                        && !token.isBlank()) {
                                    builder.queryParam(
                                            "pageToken",
                                            token
                                    );
                                }

                                return builder.build(jobId);
                            })
                            .headers(headers ->
                                    headers.setBearerAuth(accessToken)
                            )
                            .retrieve()
                            .body(ReportsResponse.class);

            if (response == null) {
                break;
            }

            if (response.reports() != null) {
                reports.addAll(response.reports());
            }

            pageToken = response.nextPageToken();
        } while (pageToken != null && !pageToken.isBlank());

        return List.copyOf(reports);
    }

    public String downloadReport(
            String downloadUrl
    ) {
        if (downloadUrl == null || downloadUrl.isBlank()) {
            throw new IllegalArgumentException(
                    "YouTube Reporting download URL is required"
            );
        }

        String accessToken =
                youTubeOAuthService.getAuthorizedAccessToken();

        String csv =
                RestClient.create()
                        .get()
                        .uri(URI.create(downloadUrl))
                        .headers(headers ->
                                headers.setBearerAuth(accessToken)
                        )
                        .retrieve()
                        .body(String.class);

        return csv == null ? "" : csv;
    }

    private List<ReportingJob> listJobs(
            String accessToken
    ) {
        List<ReportingJob> jobs = new ArrayList<>();
        String pageToken = null;

        do {
            String token = pageToken;

            JobsResponse response =
                    restClient.get()
                            .uri(uriBuilder -> {
                                var builder =
                                        uriBuilder.path("/v1/jobs");

                                if (token != null
                                        && !token.isBlank()) {
                                    builder.queryParam(
                                            "pageToken",
                                            token
                                    );
                                }

                                return builder.build();
                            })
                            .headers(headers ->
                                    headers.setBearerAuth(accessToken)
                            )
                            .retrieve()
                            .body(JobsResponse.class);

            if (response == null) {
                break;
            }

            if (response.jobs() != null) {
                jobs.addAll(response.jobs());
            }

            pageToken = response.nextPageToken();
        } while (pageToken != null && !pageToken.isBlank());

        return List.copyOf(jobs);
    }

    public record ReportingJob(
            String id,
            String reportTypeId,
            String name,
            String createTime,
            String expireTime
    ) {
    }

    public record ReportingReport(
            String id,
            String jobId,
            String startTime,
            String endTime,
            String createTime,
            String jobExpireTime,
            String downloadUrl
    ) {
    }

    private record JobsResponse(
            List<ReportingJob> jobs,
            String nextPageToken
    ) {
    }

    private record ReportsResponse(
            List<ReportingReport> reports,
            String nextPageToken
    ) {
    }
}
