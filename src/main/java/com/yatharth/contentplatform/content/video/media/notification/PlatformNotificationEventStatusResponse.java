package com.yatharth.contentplatform.content.video.media.notification;

import java.time.Instant;

public record PlatformNotificationEventStatusResponse(
        Long eventId,
        PlatformNotificationKind notificationKind,
        String sourceSystem,
        String title,
        String deliveryStatus,
        Integer deliveryAttemptCount,
        Instant nextAttemptAt,
        String lastDeliveryError,
        Instant createdAt,
        Instant deliveredAt
) {
}
