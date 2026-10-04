package com.yatharth.contentplatform.content.video.media.notification;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.LinkedHashMap;
import java.util.Map;

@Component
@RequiredArgsConstructor
public class TelegramMediaJobNotificationSender
        implements MediaJobNotificationSender {

    private static final int MAX_ERROR_LENGTH = 700;

    private final MediaJobNotificationProperties properties;
    private final ObjectMapper objectMapper;

    private final HttpClient httpClient = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(10))
            .build();

    @Override
    public String provider() {
        return "telegram";
    }

    @Override
    public void send(MediaJobNotificationEvent event) {
        String token = required(
                properties.telegramBotToken(),
                "TELEGRAM_BOT_TOKEN"
        );
        String chatId = required(
                properties.telegramChatId(),
                "TELEGRAM_CHAT_ID"
        );

        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("chat_id", chatId);
        payload.put("text", formatMessage(event));
        payload.put("disable_web_page_preview", true);

        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(
                        "https://api.telegram.org/bot"
                                + token
                                + "/sendMessage"
                ))
                .timeout(Duration.ofSeconds(20))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(
                        toJson(payload)
                ))
                .build();

        try {
            HttpResponse<String> response = httpClient.send(
                    request,
                    HttpResponse.BodyHandlers.ofString()
            );
            if (response.statusCode() < 200
                    || response.statusCode() >= 300) {
                throw new IllegalStateException(
                        "Telegram sendMessage returned HTTP "
                                + response.statusCode()
                );
            }
        } catch (InterruptedException exception) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException(
                    "Telegram notification interrupted",
                    exception
            );
        } catch (java.io.IOException exception) {
            throw new IllegalStateException(
                    "Telegram notification request failed",
                    exception
            );
        }
    }

    String formatMessage(MediaJobNotificationEvent event) {
        boolean testNotification = event.getFromStatus() != null
                && event.getFromStatus() == event.getToStatus();

        if (testNotification) {
            return "🧪 Notification test\n#"
                    + event.getMediaJobId()
                    + " • "
                    + event.getToStatus().name().toLowerCase();
        }

        StringBuilder message = new StringBuilder();

        switch (event.getToStatus()) {
            case QUEUED -> {
                if (event.getJobRetryCount() != null
                        && event.getJobRetryCount() > 0) {
                    message.append("🔁 Render retry queued");
                } else {
                    message.append("🕒 Short queued");
                }
            }
            case PROCESSING -> message.append("🎬 Rendering short");
            case PAUSED -> message.append("⏸️ Render paused");
            case COMPLETED -> message.append("✅ Short generated");
            case FAILED -> message.append("❌ Render failed");
        }

        message.append("\n#").append(event.getMediaJobId());

        if (event.getToStatus() == MediaProcessingJobStatus.COMPLETED
                && event.getDurationSeconds() != null) {
            message.append(" • ")
                    .append(event.getDurationSeconds())
                    .append("s");
        }

        if (event.getToStatus() == MediaProcessingJobStatus.FAILED
                && event.getErrorMessage() != null
                && !event.getErrorMessage().isBlank()) {
            message.append("\n")
                    .append(shorten(event.getErrorMessage(), 140));
        }

        return message.toString();
    }

    private String statusEmoji(MediaJobNotificationEvent event) {
        if (event.getToStatus() == null) {
            return "🎬";
        }
        return switch (event.getToStatus()) {
            case QUEUED -> "🕒";
            case PROCESSING -> "⚙️";
            case PAUSED -> "⏸️";
            case COMPLETED -> "✅";
            case FAILED -> "❌";
        };
    }

    private String shorten(String value) {
        return shorten(value, MAX_ERROR_LENGTH);
    }

    private String shorten(String value, int maxLength) {
        String normalized = value.replaceAll("\\s+", " ").trim();
        if (normalized.length() <= maxLength) {
            return normalized;
        }
        return normalized.substring(0, maxLength - 3) + "...";
    }

    private String toJson(Map<String, Object> payload) {
        try {
            return objectMapper.writeValueAsString(payload);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to serialize Telegram notification",
                    exception
            );
        }
    }

    private String required(String value, String envName) {
        if (value == null || value.isBlank()) {
            throw new IllegalStateException(
                    envName + " is required when media notifications are enabled"
            );
        }
        return value.trim();
    }
}
