package com.yatharth.contentplatform.youtube.analytics;

import com.yatharth.contentplatform.youtube.auth.YouTubeOAuthService;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Component
public class YouTubeAnalyticsReportClient {

    private static final String BASE_URL =
            "https://youtubeanalytics.googleapis.com/v2";

    private final YouTubeOAuthService youTubeOAuthService;
    private final RestClient restClient;

    public YouTubeAnalyticsReportClient(
            YouTubeOAuthService youTubeOAuthService
    ) {
        this.youTubeOAuthService = youTubeOAuthService;
        this.restClient = RestClient.builder()
                .baseUrl(BASE_URL)
                .build();
    }

    public List<Map<String, Object>> query(
            LocalDate startDate,
            LocalDate endDate,
            String metrics,
            String dimensions,
            String filters,
            String sort
    ) {
        return query(startDate, endDate, metrics, dimensions, filters, sort, null);
    }

    /**
     * Google requires maxResults <= 200 for top-videos (dimension=video)
     * reports. Keep the optional limit explicit for the mandatory live gate
     * while preserving existing report-query callers.
     */
    public List<Map<String, Object>> query(
            LocalDate startDate,
            LocalDate endDate,
            String metrics,
            String dimensions,
            String filters,
            String sort,
            Integer maxResults
    ) {
        if (maxResults != null && (maxResults < 1 || maxResults > 200)) {
            throw new IllegalArgumentException(
                    "YouTube Analytics maxResults must be between 1 and 200");
        }
        String accessToken =
                youTubeOAuthService.getAuthorizedAccessToken();

        AnalyticsResponse response =
                restClient.get()
                        .uri(uriBuilder -> {
                            var builder = uriBuilder
                                    .path("/reports")
                                    .queryParam("ids", "channel==MINE")
                                    .queryParam(
                                            "startDate",
                                            startDate.toString()
                                    )
                                    .queryParam(
                                            "endDate",
                                            endDate.toString()
                                    )
                                    .queryParam("metrics", metrics);

                            if (dimensions != null
                                    && !dimensions.isBlank()) {
                                builder.queryParam(
                                        "dimensions",
                                        dimensions
                                );
                            }
                            if (filters != null
                                    && !filters.isBlank()) {
                                builder.queryParam(
                                        "filters",
                                        filters
                                );
                            }
                            if (sort != null
                                    && !sort.isBlank()) {
                                builder.queryParam(
                                        "sort",
                                        sort
                                );
                            }
                            if (maxResults != null) {
                                builder.queryParam("maxResults", maxResults);
                            }

                            return builder.build();
                        })
                        .headers(headers ->
                                headers.setBearerAuth(accessToken)
                        )
                        .retrieve()
                        .body(AnalyticsResponse.class);

        if (response == null
                || response.rows() == null
                || response.rows().isEmpty()) {
            return List.of();
        }

        if (response.columnHeaders() == null
                || response.columnHeaders().isEmpty()) {
            throw new IllegalStateException(
                    "YouTube Analytics response has rows but no columns"
            );
        }

        List<Map<String, Object>> mapped = new ArrayList<>();

        for (List<Object> row : response.rows()) {
            Map<String, Object> values = new LinkedHashMap<>();

            for (int index = 0;
                 index < response.columnHeaders().size();
                 index++) {
                Object value =
                        index < row.size()
                                ? row.get(index)
                                : null;

                values.put(
                        response.columnHeaders()
                                .get(index)
                                .name(),
                        value
                );
            }

            mapped.add(values);
        }

        return List.copyOf(mapped);
    }

    private record AnalyticsResponse(
            List<ColumnHeader> columnHeaders,
            List<List<Object>> rows
    ) {
    }

    private record ColumnHeader(
            String name,
            String columnType,
            String dataType
    ) {
    }
}
