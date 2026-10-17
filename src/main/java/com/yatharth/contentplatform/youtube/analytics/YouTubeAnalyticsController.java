package com.yatharth.contentplatform.youtube.analytics;

import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.*;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/youtube/analytics")
@RequiredArgsConstructor
public class YouTubeAnalyticsController {

    private final YouTubeAnalyticsSyncService syncService;
    private final YouTubeAnalyticsRepository analyticsRepository;
    private final YouTubeLivePreflightService livePreflightService;

    @Value("${youtube.analytics.enabled:true}")
    private boolean enabled;

    @Value("${youtube.analytics.sync-poll-ms:1800000}")
    private long syncPollMs;

    @Value("${youtube.analytics.refresh-lookback-days:14}")
    private int refreshLookbackDays;

    @GetMapping("/status")
    public Map<String, Object> status() {
        return Map.of(
                "enabled", enabled,
                "syncPollMs", syncPollMs,
                "refreshLookbackDays", refreshLookbackDays
        );
    }

    @PostMapping("/sync")
    public YouTubeAnalyticsSyncService.SyncResult sync(
            @RequestParam(defaultValue = "false") boolean backfill
    ) {
        return syncService.sync(backfill);
    }

    /**
     * Mandatory direct read-only Data API + Analytics API check.
     * Does not read cached DB rows, sync snapshots or upload/schedule videos.
     */
    @GetMapping("/live-preflight")
    public YouTubeLivePreflightService.PreflightResult livePreflight(
            @RequestParam YouTubeLivePreflightService.Trigger trigger,
            @RequestParam(defaultValue = "28") int days
    ) {
        return livePreflightService.check(trigger, days);
    }

    @GetMapping("/channel")
    public Map<String, Object> channel(
            @RequestParam(defaultValue = "30") int days
    ) {
        return analyticsRepository.channelSummary(
                boundedDays(days)
        );
    }

    @GetMapping("/videos")
    public List<Map<String, Object>> videos(
            @RequestParam(defaultValue = "30") int days
    ) {
        return analyticsRepository.videoSummaries(
                boundedDays(days)
        );
    }

    @GetMapping("/videos/{videoId}")
    public Map<String, Object> video(
            @PathVariable String videoId,
            @RequestParam(defaultValue = "30") int days
    ) {
        int boundedDays = boundedDays(days);

        Map<String, Object> summary =
                analyticsRepository.videoSummary(
                                videoId,
                                boundedDays
                        )
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "YouTube analytics video not found: "
                                                + videoId
                                )
                        );

        Map<String, Object> result = new LinkedHashMap<>();
        result.put("summary", summary);
        result.put(
                "daily",
                analyticsRepository.dailyMetrics(
                        videoId,
                        boundedDays
                )
        );
        result.put(
                "analyticsSnapshots",
                analyticsRepository.snapshots(
                        videoId,
                        100
                )
        );
        result.put(
                "realtimeSnapshots",
                analyticsRepository.realtimeSnapshots(
                        videoId,
                        100
                )
        );
        result.put(
                "trafficSources",
                analyticsRepository.trafficSources(videoId)
        );
        result.put(
                "reach",
                analyticsRepository.reachDaily(
                        videoId,
                        boundedDays
                )
        );
        result.put(
                "retention",
                analyticsRepository.retention(videoId)
        );

        return result;
    }

    @GetMapping("/videos/{videoId}/retention")
    public List<Map<String, Object>> retention(
            @PathVariable String videoId
    ) {
        return analyticsRepository.retention(videoId);
    }

    @GetMapping("/videos/{videoId}/reach")
    public List<Map<String, Object>> reach(
            @PathVariable String videoId,
            @RequestParam(defaultValue = "30") int days
    ) {
        return analyticsRepository.reachDaily(
                videoId,
                boundedDays(days)
        );
    }

    @GetMapping("/videos/{videoId}/traffic-sources")
    public List<Map<String, Object>> trafficSources(
            @PathVariable String videoId
    ) {
        return analyticsRepository.trafficSources(videoId);
    }

    private int boundedDays(int days) {
        return Math.max(
                1,
                Math.min(days, 3650)
        );
    }
}
