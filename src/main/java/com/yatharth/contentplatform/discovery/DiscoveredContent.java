package com.yatharth.contentplatform.discovery;

import java.time.Instant;

public record DiscoveredContent(
        String externalId,
        String title,
        String description,
        String url,
        String thumbnailUrl,
        String authorName,
        Instant publishedAt,
        Integer durationSeconds,
        Long viewCount,
        Long likeCount,
        Long commentCount
) {
}