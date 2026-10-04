package com.yatharth.contentplatform.youtube.analytics;

import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class YouTubeReachReportingService {

    private final YouTubeReportingClient reportingClient;
    private final YouTubeAnalyticsRepository analyticsRepository;

    public ReachSyncResult syncReach() {
        Instant startedAt = Instant.now();

        YouTubeReportingClient.ReportingJob job =
                reportingClient.ensureReachJob();

        analyticsRepository.upsertReportingJob(
                job,
                Instant.now()
        );

        List<YouTubeReportingClient.ReportingReport> reports =
                reportingClient.listReports(job.id())
                        .stream()
                        .sorted(
                                Comparator.comparing(
                                        report ->
                                                defaultString(
                                                        report.createTime()
                                                )
                                )
                        )
                        .toList();

        int reportsProcessed = 0;
        int rowsUpserted = 0;
        int unknownVideoRowsSkipped = 0;

        for (YouTubeReportingClient.ReportingReport report : reports) {
            if (report.id() == null
                    || report.id().isBlank()
                    || analyticsRepository.reportingReportProcessed(
                            report.id()
                    )) {
                continue;
            }

            String csv =
                    reportingClient.downloadReport(
                            report.downloadUrl()
                    );

            ReachImportResult imported =
                    importCsv(csv);

            rowsUpserted += imported.rowsUpserted();
            unknownVideoRowsSkipped +=
                    imported.unknownVideoRowsSkipped();

            analyticsRepository.markReportingReportProcessed(
                    report,
                    Instant.now()
            );
            reportsProcessed++;
        }

        String status =
                reports.isEmpty()
                        ? "WAITING_FOR_REPORT"
                        : reportsProcessed == 0
                                ? "UP_TO_DATE"
                                : "IMPORTED";

        return new ReachSyncResult(
                job.id(),
                job.reportTypeId(),
                status,
                reports.size(),
                reportsProcessed,
                rowsUpserted,
                unknownVideoRowsSkipped,
                startedAt,
                Instant.now()
        );
    }

    ReachImportResult importCsv(String csv) {
        if (csv == null || csv.isBlank()) {
            return new ReachImportResult(0, 0);
        }

        String[] lines = csv.split("\\R");
        if (lines.length == 0) {
            return new ReachImportResult(0, 0);
        }

        String[] headers = splitCsvLine(lines[0]);
        Map<String, Integer> indexes = new HashMap<>();

        for (int index = 0; index < headers.length; index++) {
            indexes.put(headers[index].trim(), index);
        }

        int dateIndex = requiredIndex(indexes, "date");
        int videoIdIndex = requiredIndex(indexes, "video_id");
        int impressionsIndex =
                requiredIndex(
                        indexes,
                        "video_thumbnail_impressions"
                );
        int ctrIndex =
                requiredIndex(
                        indexes,
                        "video_thumbnail_impressions_ctr"
                );

        int rowsUpserted = 0;
        int unknownVideoRowsSkipped = 0;
        Instant syncedAt = Instant.now();

        for (int lineIndex = 1;
             lineIndex < lines.length;
             lineIndex++) {
            String line = lines[lineIndex];

            if (line == null || line.isBlank()) {
                continue;
            }

            String[] values = splitCsvLine(line);
            int requiredLength =
                    Math.max(
                            Math.max(dateIndex, videoIdIndex),
                            Math.max(impressionsIndex, ctrIndex)
                    ) + 1;

            if (values.length < requiredLength) {
                throw new IllegalStateException(
                        "YouTube reach report row has fewer columns "
                                + "than its header"
                );
            }

            String videoId =
                    values[videoIdIndex].trim();

            if (videoId.isBlank()
                    || !analyticsRepository.videoExists(videoId)) {
                unknownVideoRowsSkipped++;
                continue;
            }

            analyticsRepository.upsertReachDaily(
                    videoId,
                    parseReportDate(
                            values[dateIndex].trim()
                    ),
                    parseLong(
                            values[impressionsIndex]
                    ),
                    parseDouble(
                            values[ctrIndex]
                    ),
                    syncedAt
            );
            rowsUpserted++;
        }

        return new ReachImportResult(
                rowsUpserted,
                unknownVideoRowsSkipped
        );
    }

    private int requiredIndex(
            Map<String, Integer> indexes,
            String name
    ) {
        Integer index = indexes.get(name);

        if (index == null) {
            throw new IllegalStateException(
                    "YouTube reach report is missing column: "
                            + name
            );
        }

        return index;
    }

    private LocalDate parseReportDate(String value) {
        if (value.matches("\\d{8}")) {
            return LocalDate.parse(
                    value,
                    DateTimeFormatter.BASIC_ISO_DATE
            );
        }
        return LocalDate.parse(value);
    }

    private long parseLong(String value) {
        String normalized = value == null ? "" : value.trim();
        return normalized.isBlank()
                ? 0L
                : Long.parseLong(normalized);
    }

    private double parseDouble(String value) {
        String normalized = value == null ? "" : value.trim();
        return normalized.isBlank()
                ? 0.0
                : Double.parseDouble(normalized);
    }

    private String[] splitCsvLine(String line) {
        List<String> values = new ArrayList<>();
        StringBuilder current = new StringBuilder();
        boolean quoted = false;

        for (int index = 0; index < line.length(); index++) {
            char value = line.charAt(index);

            if (value == '"') {
                if (quoted
                        && index + 1 < line.length()
                        && line.charAt(index + 1) == '"') {
                    current.append('"');
                    index++;
                } else {
                    quoted = !quoted;
                }
            } else if (value == ',' && !quoted) {
                values.add(current.toString());
                current.setLength(0);
            } else {
                current.append(value);
            }
        }

        values.add(current.toString());

        return values.toArray(String[]::new);
    }

    private String defaultString(String value) {
        return value == null ? "" : value;
    }

    record ReachImportResult(
            int rowsUpserted,
            int unknownVideoRowsSkipped
    ) {
    }

    public record ReachSyncResult(
            String jobId,
            String reportTypeId,
            String status,
            int reportsAvailable,
            int reportsProcessed,
            int rowsUpserted,
            int unknownVideoRowsSkipped,
            Instant startedAt,
            Instant completedAt
    ) {
    }
}
