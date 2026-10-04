package com.yatharth.contentplatform.content.video.media.notification;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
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
        StringBuilder message = new StringBuilder();

        boolean testNotification = event.getFromStatus() != null
                && event.getFromStatus() == event.getToStatus();

        if (testNotification) {
            message.append("🧪 Media notification test — job #")
                    .append(event.getMediaJobId())
                    .append(" (")
                    .append(event.getToStatus())
                    .append(")");
        } else {
            message.append(statusEmoji(event))
                    .append(" Media job #")
                    .append(event.getMediaJobId())
                    .append(": ")
                    .append(event.getToStatus());
        }

        if (event.getJobType() != null) {
            message.append("\nType: ").append(event.getJobType());
        }
        if (event.getSourceContentId() != null) {
            message.append("\nSource: ").append(event.getSourceContentId());
        }
        if (event.getCandidateKey() != null
                && !event.getCandidateKey().isBlank()) {
            message.append("\nCandidate: ").append(event.getCandidateKey());
        }

        message.append("\nTransition: ")
                .append(
                        event.getFromStatus() == null
                                ? "NEW"
                                : event.getFromStatus()
                )
                .append(" -> ")
                .append(event.getToStatus());

        if (event.getJobRetryCount() != null
                && event.getJobRetryCount() > 0) {
            message.append("\nJob retry: ")
                    .append(event.getJobRetryCount());
        }
        if (event.getOutputFilePath() != null
                && !event.getOutputFilePath().isBlank()) {
            message.append("\nOutput: ")
                    .append(event.getOutputFilePath());
        }
        if (event.getDurationSeconds() != null) {
            message.append("\nDuration: ")
                    .append(event.getDurationSeconds())
                    .append("s");
        }
        if (event.getErrorMessage() != null
                && !event.getErrorMessage().isBlank()) {
            message.append("\nError: ")
                    .append(shorten(event.getErrorMessage()));
        }

        if (event.getId() != null) {
            message.append("\nEvent: ").append(event.getId());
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
        String normalized = value.replaceAll("\\s+", " ").trim();
        if (normalized.length() <= MAX_ERROR_LENGTH) {
            return normalized;
        }
        return normalized.substring(0, MAX_ERROR_LENGTH - 3) + "...";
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
