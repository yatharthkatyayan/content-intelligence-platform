package com.yatharth.contentplatform.publication.service;

import com.yatharth.contentplatform.publication.repository.PublicationRepository;
import com.yatharth.contentplatform.youtube.analytics.YouTubeLivePreflightService;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.*;

class YouTubeReleasePlanningLivePreflightTests {

    @Test
    void schedulingCannotRecommendFromDatabaseWhenGooglePreflightFails() {
        var preflight = mock(YouTubeLivePreflightService.class);
        var publications = mock(PublicationRepository.class);
        when(preflight.check(
                YouTubeLivePreflightService.Trigger.SCHEDULE_RECOMMENDATION, 28))
                .thenThrow(new IllegalStateException("LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED"));
        var planner = new YouTubeReleasePlanningService(preflight, publications);

        assertThatThrownBy(() -> planner.recommend(28, 1))
                .hasMessageContaining("LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED");
        verifyNoInteractions(publications);
    }

    @Test
    void scheduleResponseDisclosesLiveEvidenceAndStudioOnlyUncertainty() {
        var preflight = mock(YouTubeLivePreflightService.class);
        var publications = mock(PublicationRepository.class);
        when(publications.findAllByOrderByIdDesc()).thenReturn(List.of());
        when(preflight.check(
                YouTubeLivePreflightService.Trigger.SCHEDULE_RECOMMENDATION, 28))
                .thenReturn(new YouTubeLivePreflightService.PreflightResult(
                        "SCHEDULE_RECOMMENDATION", "LIVE_YOUTUBE_API_PREFLIGHT_PASSED_WITH_STUDIO_CHECKS_PENDING",
                        Instant.now(), Instant.now(), "mine", "Channel",
                        List.of("videos.list", "analytics.reports.query"),
                        LocalDate.now().minusDays(28), LocalDate.now().minusDays(1),
                        LocalDate.now().minusDays(2), List.of(), List.of(),
                        List.of(), List.of(), List.of(),
                        List.of(Map.of("country", "US", "estimatedMinutesWatched", 100)),
                        List.of(), List.of(Instant.now().plusSeconds(3600)),
                        1, 0, true, true, true, "Studio checks pending"));
        var planner = new YouTubeReleasePlanningService(preflight, publications);

        Map<String, Object> response = planner.recommend(28, 1);
        assertThat(response).containsEntry("evidence", "LIVE_DATA_AND_ANALYTICS_API_DIRECT")
                .containsEntry("studioRightsCheckPending", true)
                .containsEntry("studioScheduleReconciliationPending", true);
        assertThat((List<?>) response.get("existingScheduledOrPublished")).hasSize(1);
        verify(preflight).check(YouTubeLivePreflightService.Trigger.SCHEDULE_RECOMMENDATION, 28);
    }
}
