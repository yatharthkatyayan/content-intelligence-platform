package com.yatharth.contentplatform.youtube.analytics;

public record YouTubeTrafficSourceMetric(
        String trafficSourceType,
        long engagedViews,
        long views,
        double estimatedMinutesWatched
) {
}
