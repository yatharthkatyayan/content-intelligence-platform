package com.yatharth.contentplatform.youtube.analytics;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
@Slf4j
public class YouTubeAnalyticsSyncScheduler {

    private final YouTubeAnalyticsSyncService syncService;

    @Value("${youtube.analytics.enabled:true}")
    private boolean enabled;

    @Scheduled(
            fixedDelayString =
                    "${youtube.analytics.sync-poll-ms:1800000}",
            scheduler = "analyticsTaskScheduler"
    )
    public void syncRecentPerformance() {
        if (!enabled) {
            return;
        }

        try {
            var result = syncService.sync(false);

            log.info(
                    "[YOUTUBE-ANALYTICS] synced channel={} videos={} "
                            + "dailyRows={} failures={}",
                    result.channelId(),
                    result.videosDiscovered(),
                    result.dailyRowsUpserted(),
                    result.failures().size()
            );
        } catch (RuntimeException exception) {
            log.warn(
                    "[YOUTUBE-ANALYTICS] scheduled sync failed: {}",
                    exception.getMessage()
            );
        }
    }
}
