package com.yatharth.contentplatform.content.video.media.notification;

import java.util.Map;

public record PlatformNotificationRequest(
        PlatformNotificationKind notificationKind,
        String sourceSystem,
        String taskId,
        String taskType,
        String taskStatus,
        String title,
        String message,
        Double elapsedSeconds,
        String actionLabel,
        String actionUrl,
        Map<String, Object> metadata
) {
}
