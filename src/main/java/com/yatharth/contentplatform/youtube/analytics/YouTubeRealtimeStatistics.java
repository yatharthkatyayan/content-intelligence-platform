package com.yatharth.contentplatform.youtube.analytics;

public record YouTubeRealtimeStatistics(
        String videoId,
        long views,
        long likes,
        long comments
) {
}
