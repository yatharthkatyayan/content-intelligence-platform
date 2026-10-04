package com.yatharth.contentplatform.youtube.analytics;

public record YouTubeRetentionPoint(
        double elapsedVideoTimeRatio,
        Double audienceWatchRatio,
        Double relativeRetentionPerformance
) {
}
