package com.yatharth.contentplatform.publication.service;

import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Advisory, deterministic scheduler. Never changes YouTube privacy.
 * Geo watch time is a weight, not an unsupported hour-of-day analytics claim.
 */
public final class YouTubeReleaseSlotPolicy {

    static final ZoneId EAST = ZoneId.of("America/New_York");
    static final ZoneId WEST = ZoneId.of("America/Los_Angeles");
    static final ZoneId INDIA = ZoneId.of("Asia/Kolkata");
    public static final int MIN_INTERVAL_HOURS = 3;

    private YouTubeReleaseSlotPolicy() {
    }

    public record AudienceRegion(
            String country,
            ZoneId zone,
            double watchMinutes
    ) {
    }

    public record Recommendation(
            Instant publishAt,
            String easternTime,
            String pacificTime,
            String indiaTime,
            double score
    ) {
    }

    public static List<Recommendation> recommend(
            Instant now,
            List<AudienceRegion> audience,
            List<Instant> alreadyScheduled,
            int count
    ) {
        if (count < 1 || count > 3) {
            throw new IllegalArgumentException("Count must be 1 to 3");
        }
        List<AudienceRegion> weights = audience == null
                ? List.of() : audience.stream()
                .filter(x -> x != null && x.zone() != null
                        && x.watchMinutes() > 0
                        && Double.isFinite(x.watchMinutes()))
                .toList();
        // Provisional US coast model, used only if YouTube returns no
        // accessible/reliable country data (never call it measured geography).
        if (weights.isEmpty()) {
            weights = List.of(
                    new AudienceRegion("US", EAST, 0.6),
                    new AudienceRegion("US", WEST, 0.4)
            );
        }

        List<Instant> occupied = new ArrayList<>(
                alreadyScheduled == null ? List.of() : alreadyScheduled.stream()
                        .filter(x -> x != null).toList()
        );
        List<Recommendation> results = new ArrayList<>();
        Instant earliest = now.plus(Duration.ofMinutes(90))
                .truncatedTo(ChronoUnit.HOURS);
        if (!earliest.isAfter(now.plus(Duration.ofMinutes(90)))) {
            earliest = earliest.plus(1, ChronoUnit.HOURS);
        }
        Instant limit = now.plus(Duration.ofHours(72));
        for (int picked = 0; picked < count; picked++) {
            Instant best = null;
            double bestScore = -Double.MAX_VALUE;
            // Explore the next 72h; prefer an early good slot over waiting
            // for a slightly better evening on a distant date/weekend.
            for (Instant at = earliest; !at.isAfter(limit);
                 at = at.plus(30, ChronoUnit.MINUTES)) {
                ZonedDateTime eastern = at.atZone(EAST);
                if (eastern.getHour() < 11 || eastern.getHour() > 22) {
                    continue;
                }
                Instant slot = at;
                if (occupied.stream().anyMatch(x ->
                        Math.abs(Duration.between(x, slot).toMinutes())
                                < MIN_INTERVAL_HOURS * 60L)) {
                    continue;
                }
                LocalDate easternDay = eastern.toLocalDate();
                long sameDay = occupied.stream().filter(x ->
                        x.atZone(EAST).toLocalDate().equals(easternDay)).count();
                if (sameDay >= 3) {
                    continue;
                }
                double score = score(at, now, weights);
                if (score > bestScore) {
                    best = at;
                    bestScore = score;
                }
            }
            if (best == null) break;
            occupied.add(best);
            results.add(new Recommendation(
                    best,
                    best.atZone(EAST).toString(),
                    best.atZone(WEST).toString(),
                    best.atZone(INDIA).toString(),
                    Math.round(bestScore * 1000.0) / 1000.0
            ));
        }
        results.sort(Comparator.comparing(Recommendation::publishAt));
        return List.copyOf(results);
    }

    private static double score(
            Instant candidate, Instant now, List<AudienceRegion> audience
    ) {
        double total = audience.stream()
                .mapToDouble(AudienceRegion::watchMinutes).sum();
        double value = 0;
        for (AudienceRegion region : audience) {
            int hour = candidate.atZone(region.zone()).getHour();
            double fit;
            if (hour >= 18 && hour <= 21) fit = 1;
            else if (hour >= 15 && hour <= 17) fit = 0.78;
            else if (hour >= 12 && hour <= 14) fit = 0.57;
            else if (hour >= 9 && hour <= 11) fit = 0.32;
            else if (hour == 22) fit = 0.48;
            else fit = 0.12;
            value += region.watchMinutes() / total * fit;
        }
        double waitHours = Duration.between(now, candidate).toMinutes() / 60.0;
        // Do not let an unbounded delay penalty select low-activity morning
        // instead of a much stronger evening on the next US day.
        return value - 0.012 * Math.min(waitHours, 24.0);
    }

    public static List<AudienceRegion> audienceRegions(
            List<Map<String, Object>> countryRows,
            List<Map<String, Object>> usStateRows
    ) {
        List<AudienceRegion> result = new ArrayList<>();
        if (countryRows == null) return List.of();
        for (Map<String, Object> row : countryRows) {
            if (row == null) continue;
            String country = String.valueOf(row.getOrDefault("country", ""));
            double minutes = asDouble(row.get("estimatedMinutesWatched"));
            if (minutes <= 0) continue;
            if ("US".equals(country)) {
                // State-level watchtime can refine which US coast is active.
                double east = 0, west = 0, other = 0;
                if (usStateRows != null) for (Map<String, Object> state : usStateRows) {
                    String code = String.valueOf(state.getOrDefault("province", ""));
                    double watch = asDouble(state.get("estimatedMinutesWatched"));
                    if (code.matches(".*(CA|WA|OR|NV|AK|HI)$")) west += watch;
                    else if (code.matches(".*(NY|NJ|CT|MA|RI|NH|VT|ME|FL|GA|SC|NC|VA|MD|DE|PA|DC)$")) east += watch;
                    else other += watch;
                }
                double observed = east + west + other;
                if (observed > 0) {
                    result.add(new AudienceRegion(country, EAST,
                            minutes * (east + other * 0.65) / observed));
                    result.add(new AudienceRegion(country, WEST,
                            minutes * (west + other * 0.35) / observed));
                } else {
                    result.add(new AudienceRegion(country, EAST, minutes * 0.6));
                    result.add(new AudienceRegion(country, WEST, minutes * 0.4));
                }
                continue;
            }
            ZoneId zone = switch (country) {
                case "CA" -> ZoneId.of("America/Toronto");
                case "GB", "IE" -> ZoneId.of("Europe/London");
                case "IN" -> INDIA;
                case "AU" -> ZoneId.of("Australia/Sydney");
                case "DE", "FR", "IT", "ES", "NL" -> ZoneId.of("Europe/Berlin");
                case "PH" -> ZoneId.of("Asia/Manila");
                case "ID" -> ZoneId.of("Asia/Jakarta");
                case "BR" -> ZoneId.of("America/Sao_Paulo");
                default -> null;
            };
            if (zone != null) result.add(new AudienceRegion(country, zone, minutes));
        }
        return List.copyOf(result);
    }

    private static double asDouble(Object value) {
        if (value instanceof Number number) return number.doubleValue();
        try { return Double.parseDouble(String.valueOf(value)); }
        catch (Exception exception) { return 0; }
    }
}
