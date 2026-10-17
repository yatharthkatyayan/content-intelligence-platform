package com.yatharth.contentplatform.youtube.analytics;

import com.google.api.services.youtube.YouTube;
import com.google.api.services.youtube.model.Video;
import com.google.api.services.youtube.model.VideoContentDetails;
import com.google.api.services.youtube.model.VideoContentDetailsRegionRestriction;
import com.google.api.services.youtube.model.VideoListResponse;
import com.google.api.services.youtube.model.VideoSnippet;
import com.google.api.services.youtube.model.VideoStatus;
import com.google.api.services.youtube.model.VideoStatistics;
import com.yatharth.contentplatform.youtube.auth.YouTubeOAuthService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.math.BigInteger;
import java.time.Instant;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

class YouTubeLivePreflightServiceTests {
    private final YouTubeChannelCatalogService catalog = mock(YouTubeChannelCatalogService.class);
    private final YouTubeOAuthService oauth = mock(YouTubeOAuthService.class);
    private final YouTubeAnalyticsReportClient analytics = mock(YouTubeAnalyticsReportClient.class);
    private final YouTube youtube = mock(YouTube.class, RETURNS_DEEP_STUBS);
    private YouTubeLivePreflightService service;

    @BeforeEach
    void setup() throws Exception {
        service = new YouTubeLivePreflightService(catalog, oauth, analytics);
        when(catalog.loadMine()).thenReturn(new YouTubeChannelCatalogService.ChannelCatalog(
                "owner-channel", "Owned Channel", List.of(
                        new YouTubeChannelVideo("good", "owner-channel", "Good", Instant.now()),
                        new YouTubeChannelVideo("blocked", "owner-channel", "Blocked", Instant.now()))));
        when(oauth.getYouTubeClient()).thenReturn(youtube);
        when(analytics.query(any(), any(), anyString(), eq("day"), isNull(), eq("day")))
                .thenReturn(List.of(Map.of("day", "2026-10-15", "engagedViews", 14,
                        "views", 28, "averageViewPercentage", 48)));
        when(analytics.query(any(), any(), anyString(), eq("video"), isNull(), eq("-views"), eq(200)))
                .thenReturn(List.of(
                        Map.of("video", "good", "views", 100, "engagedViews", 70),
                        Map.of("video", "blocked", "views", 4, "engagedViews", 2)));
        when(analytics.query(any(), any(), anyString(), eq("country"), isNull(), anyString()))
                .thenReturn(List.of(Map.of("country", "US", "estimatedMinutesWatched", 25)));
        when(analytics.query(any(), any(), anyString(), eq("province"), anyString(), anyString()))
                .thenReturn(List.of(Map.of("province", "US-CA", "estimatedMinutesWatched", 20)));

        when(youtube.videos().list(anyList()).setId(anyList()).execute())
                .thenReturn(new VideoListResponse().setItems(List.of(
                        video("good", false),
                        video("blocked", true))));
    }

    @Test
    void eachTriggerMakesNewRemoteRoundTripsAndSeparatesBlockedVideos() throws Exception {
        var first = service.check(YouTubeLivePreflightService.Trigger.NEXT_SHORT_START, 28);
        var second = service.check(YouTubeLivePreflightService.Trigger.SCHEDULE_RECOMMENDATION, 28);

        assertThat(first.apiDirectResponseVerified()).isTrue();
        assertThat(second.apiDirectResponseVerified()).isTrue();
        assertThat(first.publicEligibleVideoCount()).isEqualTo(1);
        assertThat(first.distributionCensoredVideoCount()).isEqualTo(1);
        assertThat(first.publicEligibleVideoAnalytics()).hasSize(1);
        assertThat(first.censoredOrUnknownVideoAnalytics()).hasSize(1);
        assertThat(first.publicEligibleVideoAnalytics().getFirst().get("video"))
                .isEqualTo("good");
        assertThat(first.censoredOrUnknownVideoAnalytics().getFirst().get("video"))
                .isEqualTo("blocked");
        assertThat(first.videos()).extracting(
                YouTubeLivePreflightService.VideoState::classification)
                .containsExactly("PUBLIC_ELIGIBLE_BY_DATA_API", "REGION_RESTRICTED");
        assertThat(first.studioRightsCheckPending()).isTrue();
        assertThat(first.studioScheduleReconciliationPending()).isTrue();
        verify(catalog, times(2)).loadMine();
        verify(youtube.videos().list(anyList()).setId(anyList()), times(2)).execute();
        verify(analytics, times(2)).query(any(), any(), anyString(),
                eq("day"), isNull(), eq("day"));
        // Google requires a bounded maxResults for the top-videos report;
        // otherwise the real authenticated Analytics call fails.
        verify(analytics, times(2)).query(any(), any(), anyString(),
                eq("video"), isNull(), eq("-views"), eq(200));
    }

    @Test
    void missingVideoFailsClosedRatherThanCallingItDeleted() throws Exception {
        when(youtube.videos().list(anyList()).setId(anyList()).execute())
                .thenReturn(new VideoListResponse().setItems(List.of(video("good", false))));
        assertThatThrownBy(() -> service.check(
                YouTubeLivePreflightService.Trigger.NEXT_SHORT_START, 28))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED");
        verifyNoInteractions(analytics);
    }

    @Test
    void staleOrUnavailableAnalyticsFailsClosedWithoutDatabaseFallback() {
        when(analytics.query(any(), any(), anyString(), eq("day"), isNull(), eq("day")))
                .thenReturn(List.of());
        assertThatThrownBy(() -> service.check(
                YouTubeLivePreflightService.Trigger.SCHEDULE_RECOMMENDATION, 28))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED");
    }

    @Test
    void emptyAllowedCountryListMeansBlockedInEveryCountry() throws Exception {
        Video worldwideBlocked = video("blocked", false);
        worldwideBlocked.getContentDetails().setRegionRestriction(
                new VideoContentDetailsRegionRestriction().setAllowed(List.of()));
        when(youtube.videos().list(anyList()).setId(anyList()).execute())
                .thenReturn(new VideoListResponse().setItems(List.of(
                        video("good", false), worldwideBlocked)));
        var result = service.check(
                YouTubeLivePreflightService.Trigger.NEXT_SHORT_START, 28);
        assertThat(result.videos().get(1).classification())
                .isEqualTo("REGION_RESTRICTED");
        assertThat(result.videos().get(1).regionAllowedListPresent()).isTrue();
    }

    @Test
    void privateVideoAndScheduledVideoAreNotRankedAsPublicAndReservePublishAt()
            throws Exception {
        Video privateVideo = video("good", false);
        privateVideo.getStatus().setPrivacyStatus("private");

        Instant scheduledAt = Instant.parse("2026-10-22T16:30:00Z");
        Video scheduled = video("blocked", false);
        scheduled.getStatus().setPrivacyStatus("private")
                .setPublishAt(new com.google.api.client.util.DateTime(
                        scheduledAt.toEpochMilli()));
        when(youtube.videos().list(anyList()).setId(anyList()).execute())
                .thenReturn(new VideoListResponse().setItems(List.of(
                        privateVideo, scheduled)));

        var result = service.check(
                YouTubeLivePreflightService.Trigger.SCHEDULE_RECOMMENDATION, 28);
        assertThat(result.publicEligibleVideoCount()).isZero();
        assertThat(result.videos()).extracting(
                YouTubeLivePreflightService.VideoState::classification)
                .containsExactly("NOT_PUBLIC", "SCHEDULED");
        assertThat(result.apiScheduledSlots()).containsExactly(scheduledAt);
    }

    @Test
    void liveDataApiFailureDoesNotClaimSuccess() throws Exception {
        when(youtube.videos().list(anyList()).setId(anyList()).execute())
                .thenThrow(new java.io.IOException("private Google detail"));
        assertThatThrownBy(() -> service.check(
                YouTubeLivePreflightService.Trigger.NEXT_SHORT_START, 28))
                .hasMessageContaining("LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED")
                .hasMessageNotContaining("private Google detail");
    }

    private static Video video(String id, boolean restricted) {
        VideoContentDetails details = new VideoContentDetails();
        if (restricted) {
            details.setRegionRestriction(new VideoContentDetailsRegionRestriction()
                    .setBlocked(List.of("US")));
        }
        return new Video()
                .setId(id)
                .setSnippet(new VideoSnippet().setChannelId("owner-channel").setTitle(id))
                .setStatus(new VideoStatus()
                        .setPrivacyStatus("public").setUploadStatus("processed"))
                .setContentDetails(details)
                .setStatistics(new VideoStatistics().setViewCount(BigInteger.TEN)
                        .setLikeCount(BigInteger.ONE).setCommentCount(BigInteger.ZERO));
    }
}
