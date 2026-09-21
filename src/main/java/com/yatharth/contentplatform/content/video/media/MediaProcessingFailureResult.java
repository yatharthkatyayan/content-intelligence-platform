package com.yatharth.contentplatform.content.video.media;

import java.time.Instant;

public record MediaProcessingFailureResult(
        boolean retryScheduled,
        int retryCount,
        Instant nextAttemptAt
) {
}