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
        long cleanupPollMs,
        long r2RetentionHours,
        String r2AccountId,
        String r2Bucket,
        String r2AccessKeyId,
        String r2SecretAccessKey,
        long r2WarningBytes,
        long r2HardLimitBytes,
        long r2ClassAWarningOperations,
        long r2ClassAHardLimitOperations,
        long r2ClassBWarningOperations,
        long r2ClassBHardLimitOperations,
        long r2SignedGetReserveOperations
) {
}
