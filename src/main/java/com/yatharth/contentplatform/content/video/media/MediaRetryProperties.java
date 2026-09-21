package com.yatharth.contentplatform.content.video.media;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "content.media.retry")
public record MediaRetryProperties(
        int maxRetries,
        long baseDelaySeconds
) {
}