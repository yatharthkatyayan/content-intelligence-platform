package com.yatharth.contentplatform.content.video.media.notification;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "content.media.notifications")
public record MediaJobNotificationProperties(
        boolean enabled,
        String provider,
        long pollMs,
        int maxAttempts,
        long baseDelaySeconds,
        String telegramBotToken,
        String telegramChatId
) {
}
