package com.yatharth.contentplatform.content.video.media.notification;

import java.time.Instant;

public record PlatformNotificationStatusResponse(
        boolean enabled,
        String provider,
        boolean telegramBotTokenConfigured,
        boolean telegramChatIdConfigured,
        long pendingCount,
        long retryCount,
        long failedCount,
        long deliveredCount,
        Long oldestUndeliveredEventId,
        Instant oldestUndeliveredCreatedAt,
        Long latestProblemEventId,
        String latestProblemStatus,
        Integer latestProblemAttemptCount,
        String latestProblemError
) {
}
