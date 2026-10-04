package com.yatharth.contentplatform.content.video.media.artifact;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "content.media.rendered-access")
public record RenderedShortAccessProperties(
        boolean enabled,
        String provider,
        String localVideoRoot,
        long syncPollMs,
        int maxAttempts,
        long baseDelaySeconds,
        long signedUrlMinutes,
        String r2AccountId,
        String r2Bucket,
        String r2AccessKeyId,
        String r2SecretAccessKey,
        long r2WarningBytes,
        long r2HardLimitBytes
) {
}
