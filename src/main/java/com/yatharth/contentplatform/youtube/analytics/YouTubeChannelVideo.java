package com.yatharth.contentplatform.youtube.analytics;

import java.time.Instant;

public record YouTubeChannelVideo(
        String videoId,
        String channelId,
        String title,
        Instant publishedAt
) {
}
