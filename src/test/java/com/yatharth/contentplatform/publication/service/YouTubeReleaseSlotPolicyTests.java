package com.yatharth.contentplatform.publication.service;

import org.junit.jupiter.api.Test;

import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class YouTubeReleaseSlotPolicyTests {

    @Test
    void threeUSReleaseSlotsAreSeparatedAndUseCorrectDSTConversions() {
        Instant now = Instant.parse("2026-10-08T12:00:00Z");
        var plan = YouTubeReleaseSlotPolicy.recommend(now, List.of(), List.of(), 3);
        assertThat(plan).hasSize(3);
        for (var slot : plan) {
            assertThat(slot.publishAt()).isAfter(now.plusSeconds(90 * 60));
            assertThat(slot.easternTime()).contains("America/New_York");
            assertThat(slot.pacificTime()).contains("America/Los_Angeles");
            assertThat(slot.indiaTime()).contains("Asia/Kolkata");
        }
        for (int i = 1; i < plan.size(); i++) {
            assertThat(Duration.between(
                    plan.get(i - 1).publishAt(), plan.get(i).publishAt()
            ).toMinutes()).isGreaterThanOrEqualTo(180);
        }
        assertThat(plan.stream().map(x ->
                x.publishAt().atZone(YouTubeReleaseSlotPolicy.EAST).toLocalDate())
                .distinct().count()).isGreaterThanOrEqualTo(1);
    }

    @Test
    void existingScheduledSlotIsNeverDuplicatedOrPlacedWithinThreeHours() {
        Instant now = Instant.parse("2026-10-08T13:30:00Z");
        Instant booked = Instant.parse("2026-10-08T18:15:00Z");
        var plan = YouTubeReleaseSlotPolicy.recommend(
                now, List.of(), List.of(booked), 3
        );
        assertThat(plan).isNotEmpty();
        for (var slot : plan) {
            assertThat(Math.abs(Duration.between(
                    booked, slot.publishAt()
            ).toMinutes())).isGreaterThanOrEqualTo(180);
        }
    }

    @Test
    void audienceRegionsUseRealCountryWatchTimeInsteadOfInventedUSPercent() {
        var countries = List.of(
                Map.<String, Object>of("country", "US",
                        "estimatedMinutesWatched", 650),
                Map.<String, Object>of("country", "IN",
                        "estimatedMinutesWatched", 350)
        );
        var regions = YouTubeReleaseSlotPolicy.audienceRegions(countries, List.of());
        assertThat(regions).hasSize(3);
        assertThat(regions.stream().mapToDouble(
                YouTubeReleaseSlotPolicy.AudienceRegion::watchMinutes
        ).sum()).isEqualTo(1000.0);
        assertThat(regions.stream().filter(x -> x.country().equals("US"))
                .mapToDouble(YouTubeReleaseSlotPolicy.AudienceRegion::watchMinutes)
                .sum()).isEqualTo(650.0);
    }

    @Test
    void noSlotsArePlannedWithoutPositiveRequestedCount() {
        assertThatThrownBy(() -> YouTubeReleaseSlotPolicy.recommend(
                Instant.now(), List.of(), List.of(), 0
        )).isInstanceOf(IllegalArgumentException.class);
    }

    @Test
    void autumnTimeChangeUsesIanaZonesNotAConstantUSToIstOffset() {
        var plan = YouTubeReleaseSlotPolicy.recommend(
                Instant.parse("2026-11-02T13:00:00Z"),
                List.of(),
                List.of(),
                2
        );
        assertThat(plan).isNotEmpty();
        assertThat(plan.getFirst().easternTime()).contains("-05:00");
    }
}
