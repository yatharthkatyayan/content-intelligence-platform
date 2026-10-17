package com.yatharth.contentplatform.youtube.analytics;

import com.google.api.services.youtube.YouTube;
import com.google.api.services.youtube.model.Video;
import com.yatharth.contentplatform.youtube.auth.YouTubeOAuthService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

/**
 * Direct read-only Google API evidence for every new Short and every proposed
 * scheduling decision. No database, last-sync or response cache is used.
 *
 * Data API status cannot certify a video's Studio Content ID/copyright checks.
 */
@Service
@RequiredArgsConstructor
public class YouTubeLivePreflightService {

    public enum Trigger {
        NEXT_SHORT_START,
        SCHEDULE_RECOMMENDATION
    }

    private final YouTubeChannelCatalogService catalogService;
    private final YouTubeOAuthService oauthService;
    private final YouTubeAnalyticsReportClient analyticsClient;

    public PreflightResult check(Trigger trigger, int days) {
        if (trigger == null || days < 7 || days > 90) {
            throw new IllegalArgumentException(
                    "Live YouTube preflight requires trigger and days 7-90");
        }
        Instant startedAt = Instant.now();
        String attemptedMethod = "channels.list(mine=true)/playlistItems.list";
        try {
            // These calls MUST happen for every invocation, including after
            // the same Short's previously successful NEXT_SHORT_START call.
            var catalog = catalogService.loadMine(); // channels.list, playlistItems.list
            if (catalog.videos().isEmpty()) {
                throw new IllegalStateException("No owned videos enumerated");
            }
            attemptedMethod = "videos.list(snippet,status,contentDetails,statistics)";
            List<VideoState> videos = fetchCurrentVideoStates(catalog);
            if (videos.stream().anyMatch(v -> v.classification().equals("MISSING_FROM_API"))) {
                throw new IllegalStateException(
                        "Some owned uploads were not returned by videos.list; reconcile in Studio");
            }

            LocalDate periodEnd = LocalDate.now(ZoneOffset.UTC).minusDays(1);
            LocalDate periodStart = periodEnd.minusDays(days - 1L);
            attemptedMethod = "analytics.reports.query(day)";
            List<Map<String, Object>> daily = analyticsClient.query(
                    periodStart, periodEnd,
                    "views,engagedViews,estimatedMinutesWatched,"
                            + "averageViewDuration,averageViewPercentage",
                    "day", null, "day");
            if (daily.isEmpty()) {
                throw new IllegalStateException(
                        "Direct YouTube Analytics returned no processed daily rows");
            }
            // Video-granular Analytics prevents restricted uploads from being
            // mistaken for failing creative work based on suppressed reach.
            attemptedMethod = "analytics.reports.query(video)";
            List<Map<String, Object>> perVideo = analyticsClient.query(
                    periodStart, periodEnd,
                    "views,engagedViews,estimatedMinutesWatched,"
                            + "averageViewDuration,averageViewPercentage",
                    "video", null, "-views", 200);
            if (perVideo.isEmpty()) {
                throw new IllegalStateException(
                        "Direct YouTube Analytics returned no video-level performance rows");
            }
            Set<String> eligibleIds = videos.stream()
                    .filter(video -> "PUBLIC_ELIGIBLE_BY_DATA_API"
                            .equals(video.classification()))
                    .map(VideoState::videoId)
                    .collect(Collectors.toSet());
            List<Map<String, Object>> eligibleVideoAnalytics = perVideo.stream()
                    .filter(row -> row.get("video") != null
                            && eligibleIds.contains(row.get("video").toString()))
                    .toList();
            List<Map<String, Object>> censoredOrUnknownVideoAnalytics = perVideo.stream()
                    .filter(row -> row.get("video") == null
                            || !eligibleIds.contains(row.get("video").toString()))
                    .toList();

            attemptedMethod = "analytics.reports.query(country)";
            List<Map<String, Object>> countries = analyticsClient.query(
                    periodStart, periodEnd,
                    "views,estimatedMinutesWatched,averageViewDuration",
                    "country", null, "-estimatedMinutesWatched");
            if (countries.isEmpty()) {
                throw new IllegalStateException(
                        "Direct YouTube Analytics returned no country evidence");
            }
            List<Map<String, Object>> usStates = List.of();
            boolean provinceUnavailable = false;
            if (countries.stream().anyMatch(row -> "US".equals(row.get("country")))) {
                try {
                    attemptedMethod = "analytics.reports.query(province)";
                    usStates = analyticsClient.query(
                            periodStart, periodEnd,
                            "views,estimatedMinutesWatched,averageViewDuration",
                            "province", "country==US", "-estimatedMinutesWatched");
                } catch (RuntimeException error) {
                    provinceUnavailable = true; // optional; never invent US regional precision
                }
            }

            attemptedMethod = "validate-direct-analytics-response";
            LocalDate latestDataDay = daily.stream()
                    .map(row -> row.get("day"))
                    .filter(value -> value != null)
                    .map(value -> LocalDate.parse(value.toString()))
                    .max(LocalDate::compareTo)
                    .orElseThrow(() -> new IllegalStateException(
                            "Analytics day response was missing date evidence"));

            List<Instant> occupied = videos.stream()
                    .map(VideoState::publishAt)
                    .filter(value -> value != null)
                    .distinct()
                    .sorted()
                    .toList();
            long eligible = videos.stream().filter(v ->
                    "PUBLIC_ELIGIBLE_BY_DATA_API".equals(v.classification())).count();

            return new PreflightResult(
                    trigger.name(),
                    "LIVE_YOUTUBE_API_PREFLIGHT_PASSED_WITH_STUDIO_CHECKS_PENDING",
                    startedAt, Instant.now(), catalog.channelId(),
                    catalog.channelTitle(),
                    List.of("channels.list(mine=true)", "playlistItems.list(uploads)",
                            "videos.list(snippet,status,contentDetails,statistics)",
                            "analytics.reports.query(day)",
                            "analytics.reports.query(video)",
                            "analytics.reports.query(country)",
                            provinceUnavailable ? "analytics.reports.query(province):FAILED_OPTIONAL"
                                    : "analytics.reports.query(province):WHEN_US_PRESENT"),
                    periodStart, periodEnd, latestDataDay,
                    videos, daily, perVideo, eligibleVideoAnalytics,
                    censoredOrUnknownVideoAnalytics, countries, usStates, occupied,
                    eligible, videos.size() - eligible,
                    true, true, true,
                    "Data API privacy/upload/region checks are NOT Content ID clearance. "
                            + "Studio Restrictions/Copyright/Checks and any Studio-only schedules "
                            + "must be reviewed by the user. Analytics is processed historical data, "
                            + "not a live hourly audience heatmap.");
        } catch (Exception exception) {
            // Do not leak OAuth bearer tokens or Google error response bodies.
            throw new YouTubeLivePreflightBlockedException(
                    "LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED: direct authenticated "
                            + "YouTube Data and Analytics read-only verification failed "
                            + "for " + trigger + "; requestedAt=" + startedAt
                            + "; failedAt=" + Instant.now()
                            + "; stage=" + attemptedMethod
                            + "; no DB fallback is permitted",
                    exception);
        }
    }

    private List<VideoState> fetchCurrentVideoStates(
            YouTubeChannelCatalogService.ChannelCatalog catalog
    ) throws Exception {
        YouTube youtube = oauthService.getYouTubeClient();
        List<VideoState> result = new ArrayList<>();
        List<YouTubeChannelVideo> uploads = catalog.videos();
        for (int start = 0; start < uploads.size(); start += 50) {
            List<YouTubeChannelVideo> batch = uploads.subList(
                    start, Math.min(start + 50, uploads.size()));
            List<String> ids = batch.stream().map(YouTubeChannelVideo::videoId).toList();
            var response = youtube.videos()
                    .list(List.of("snippet", "status", "contentDetails", "statistics"))
                    .setId(ids)
                    .execute();
            Map<String, Video> returned = new HashMap<>();
            if (response.getItems() != null) {
                for (Video video : response.getItems()) {
                    if (video.getId() != null) {
                        returned.put(video.getId(), video);
                    }
                }
            }
            for (YouTubeChannelVideo uploaded : batch) {
                Video video = returned.get(uploaded.videoId());
                if (video == null) {
                    result.add(new VideoState(uploaded.videoId(), uploaded.title(),
                            "UNKNOWN", "UNKNOWN", null, "MISSING_FROM_API",
                            false, false, List.of(), List.of(), null, null, false,
                            null, null, null, "UNKNOWN"));
                    continue;
                }
                if (video.getSnippet() == null
                        || !catalog.channelId().equals(video.getSnippet().getChannelId())
                        || video.getStatus() == null || video.getContentDetails() == null) {
                    throw new IllegalStateException(
                            "Owned video status/channel identity could not be verified");
                }
                var status = video.getStatus();
                var region = video.getContentDetails().getRegionRestriction();
                // An explicitly present EMPTY allowed list means blocked everywhere.
                boolean hasAllowedRegions = region != null && region.getAllowed() != null;
                boolean hasBlockedRegions = region != null && region.getBlocked() != null
                        && !region.getBlocked().isEmpty();
                String privacy = status.getPrivacyStatus();
                String upload = status.getUploadStatus();
                if (privacy == null || upload == null) {
                    throw new IllegalStateException(
                            "Incomplete privacy or upload status from videos.list");
                }
                boolean licensedContent =
                        Boolean.TRUE.equals(video.getContentDetails().getLicensedContent());
                Instant publishAt = status.getPublishAt() == null ? null
                        : Instant.ofEpochMilli(status.getPublishAt().getValue());
                String classification;
                if (!"processed".equals(upload)) {
                    classification = "UPLOAD_NOT_PROCESSED_OR_FAILED";
                } else if (hasAllowedRegions || hasBlockedRegions) {
                    classification = "REGION_RESTRICTED";
                } else if (publishAt != null) {
                    classification = "SCHEDULED";
                } else if (licensedContent) {
                    // "Licensed content" can signal a partner claim, but
                    // is NOT evidence that a video is blocked or unblocked.
                    classification = "LICENSED_CONTENT_STUDIO_REVIEW";
                } else if ("private".equals(privacy) || "unlisted".equals(privacy)) {
                    classification = "NOT_PUBLIC";
                } else if ("public".equals(privacy)) {
                    classification = "PUBLIC_ELIGIBLE_BY_DATA_API";
                } else {
                    classification = "UNKNOWN_VISIBILITY";
                }
                var stats = video.getStatistics();
                result.add(new VideoState(
                        video.getId(), video.getSnippet().getTitle(),
                        privacy, upload, publishAt, classification,
                        hasAllowedRegions, hasBlockedRegions,
                        region == null || region.getAllowed() == null ? List.of()
                                : List.copyOf(region.getAllowed()),
                        region == null || region.getBlocked() == null ? List.of()
                                : List.copyOf(region.getBlocked()),
                        status.getFailureReason(), status.getRejectionReason(),
                        licensedContent,
                        stats == null || stats.getViewCount() == null ? null
                                : stats.getViewCount().longValue(),
                        stats == null || stats.getLikeCount() == null ? null
                                : stats.getLikeCount().longValue(),
                        stats == null || stats.getCommentCount() == null ? null
                                : stats.getCommentCount().longValue(),
                        "CLAIM_OR_RESTRICTION_NOT_API_VERIFIED"));
            }
        }
        return List.copyOf(result);
    }

    public record VideoState(
            String videoId, String title, String privacyStatus,
            String uploadStatus, Instant publishAt, String classification,
            boolean regionAllowedListPresent, boolean regionBlockedListPresent,
            List<String> allowedRegions, List<String> blockedRegions,
            String failureReason, String rejectionReason,
            boolean licensedContentFlag,
            Long viewCount, Long likeCount, Long commentCount,
            String studioClaimStatus
    ) {}

    public record PreflightResult(
            String trigger, String status, Instant requestedAt,
            Instant completedAt, String channelId, String channelTitle,
            List<String> googleApiMethods, LocalDate periodStart,
            LocalDate periodEnd, LocalDate latestProcessedAnalyticsDay,
            List<VideoState> videos, List<Map<String, Object>> dailyAnalytics,
            List<Map<String, Object>> videoAnalytics,
            List<Map<String, Object>> publicEligibleVideoAnalytics,
            List<Map<String, Object>> censoredOrUnknownVideoAnalytics,
            List<Map<String, Object>> countryAnalytics,
            List<Map<String, Object>> usProvinceAnalytics,
            List<Instant> apiScheduledSlots,
            long publicEligibleVideoCount, long distributionCensoredVideoCount,
            boolean apiDirectResponseVerified,
            boolean studioRightsCheckPending,
            boolean studioScheduleReconciliationPending,
            String limitations
    ) {}
}
