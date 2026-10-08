package com.yatharth.contentplatform.publication.service;

import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;
import com.yatharth.contentplatform.publication.repository.PublicationRepository;
import com.yatharth.contentplatform.youtube.analytics.YouTubeAnalyticsReportClient;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Fresh advisory release planning. It cannot upload, schedule, or publish.
 * The separate QA-led control stage must verify and apply a particular slot.
 */
@Service
@RequiredArgsConstructor
public class YouTubeReleasePlanningService {

    private final YouTubeAnalyticsReportClient analytics;
    private final PublicationRepository publications;

    public Map<String, Object> recommend(int days, int count) {
        if (days < 7 || days > 90 || count < 1 || count > 3) {
            throw new IllegalArgumentException(
                    "Scheduling lookback must be 7–90 days and count 1–3"
            );
        }
        Instant now = Instant.now();
        LocalDate end = LocalDate.now(ZoneOffset.UTC).minusDays(1);
        LocalDate start = end.minusDays(days - 1L);

        List<Map<String, Object>> countries = List.of();
        List<Map<String, Object>> usStates = List.of();
        String evidence = "LIVE_COUNTRY_ANALYTICS";
        try {
            countries = analytics.query(
                    start, end,
                    "views,estimatedMinutesWatched,averageViewDuration",
                    "country", null, "-estimatedMinutesWatched"
            );
            if (countries.stream().anyMatch(x -> "US".equals(x.get("country")))) {
                try {
                    usStates = analytics.query(
                            start, end,
                            "views,estimatedMinutesWatched,averageViewDuration",
                            "province", "country==US",
                            "-estimatedMinutesWatched"
                    );
                } catch (Exception ignored) {
                    // Country data is still valid. US coast allocation
                    // becomes a labeled heuristic, not measured by state.
                }
            }
        } catch (Exception ignored) {
            // Never expose raw Google API exception bodies or access tokens.
            evidence = "FALLBACK_NO_COUNTRY_ANALYTICS";
        }
        if (countries.isEmpty()) evidence = "FALLBACK_NO_COUNTRY_ANALYTICS";

        List<Instant> occupied = new ArrayList<>();
        for (Publication publication : publications.findAllByOrderByIdDesc()) {
            PublicationStatus status = publication.getStatus();
            if (status == PublicationStatus.SCHEDULED
                    || status == PublicationStatus.PUBLISHED) {
                Instant slot = publication.getProposedPublishAt();
                if (slot == null) slot = publication.getPublishedAt();
                if (slot != null && slot.isAfter(now.minusSeconds(86_400))) {
                    occupied.add(slot);
                }
            }
        }

        var regions = YouTubeReleaseSlotPolicy.audienceRegions(countries, usStates);
        var slots = YouTubeReleaseSlotPolicy.recommend(
                now, regions, occupied, count
        );

        List<Map<String, Object>> rankedCountries = new ArrayList<>();
        double total = countries.stream().mapToDouble(row -> {
            Object x = row.get("estimatedMinutesWatched");
            return x instanceof Number n ? Math.max(0, n.doubleValue()) : 0;
        }).sum();
        for (Map<String, Object> row : countries.stream().limit(12).toList()) {
            Map<String, Object> entry = new LinkedHashMap<>();
            entry.put("country", row.get("country"));
            entry.put("estimatedMinutesWatched", row.get("estimatedMinutesWatched"));
            Object m = row.get("estimatedMinutesWatched");
            double minutes = m instanceof Number n ? n.doubleValue() : 0;
            entry.put("watchTimeShare", total == 0 ? 0 :
                    Math.round(1000 * minutes / total) / 1000.0);
            rankedCountries.add(entry);
        }

        Map<String, Object> response = new LinkedHashMap<>();
        response.put("generatedAt", now);
        response.put("periodStart", start);
        response.put("periodEnd", end);
        response.put("evidence", evidence);
        response.put("hourlyAudienceHeatmapAvailable", false);
        response.put("usStateRowsAvailable", !usStates.isEmpty());
        response.put("targetPerDay", "2–3 QA-approved distinct Shorts");
        response.put("minimumSpacingHours", YouTubeReleaseSlotPolicy.MIN_INTERVAL_HOURS);
        response.put("existingScheduledOrPublished", occupied);
        response.put("countryWatchTime", rankedCountries);
        response.put("recommendations", slots);
        response.put("limitations",
                "Scores are provisional local-daypart preferences weighted by "
                + "the latest accessible country watch time, not measured "
                + "YouTube Studio hourly viewer activity. Never miss a QA gate "
                + "to fill a cadence quota. Refresh immediately before scheduling.");
        return response;
    }
}
