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
    private static final String SECTION_BREAK = "\n\n";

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

        if (event.getActionUrl() != null
                && !event.getActionUrl().isBlank()) {
            String actionLabel = (
                    event.getActionLabel() == null
                            || event.getActionLabel().isBlank()
            )
                    ? "Open"
                    : event.getActionLabel().trim();

            payload.put(
                    "reply_markup",
                    Map.of(
                            "inline_keyboard",
                            java.util.List.of(
                                    java.util.List.of(
                                            Map.of(
                                                    "text", actionLabel,
                                                    "url", event.getActionUrl()
                                            )
                                    )
                            )
                    )
            );
        }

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
        PlatformNotificationKind kind = event.getNotificationKind();

        if (kind != null
                && kind != PlatformNotificationKind.MEDIA_JOB) {
            return formatPlatformMessage(event, kind);
        }

        return formatMediaJobMessage(event);
    }

    private String formatPlatformMessage(
            MediaJobNotificationEvent event,
            PlatformNotificationKind kind
    ) {
        String title = switch (kind) {
            case TASK -> taskTitle(event);
            case INFO -> firstNonBlank(event.getTitle(), "ℹ️ Update");
            case APPROVAL_REQUIRED ->
                    firstNonBlank(event.getTitle(), "🟠 Approval needed");
            case ACTION_REQUIRED ->
                    firstNonBlank(event.getTitle(), "🔔 Action needed");
            case ARTIFACT_READY ->
                    firstNonBlank(event.getTitle(), "▶️ Short ready");
            case MEDIA_JOB -> "";
        };

        StringBuilder message = new StringBuilder(title);

        if (event.getMessage() != null
                && !event.getMessage().isBlank()) {
            message.append(SECTION_BREAK)
                    .append(shorten(event.getMessage(), 180));
        }

        if (event.getElapsedSeconds() != null
                && event.getElapsedSeconds() >= 0) {
            message.append(SECTION_BREAK)
                    .append("⏱ ")
                    .append(formatElapsed(event.getElapsedSeconds()));
        }

        return message.toString();
    }

    private String formatMediaJobMessage(
            MediaJobNotificationEvent event
    ) {
        boolean testNotification = event.getFromStatus() != null
                && event.getFromStatus() == event.getToStatus();

        if (testNotification) {
            return "🧪 Notification test"
                    + SECTION_BREAK
                    + "#"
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

        message.append(SECTION_BREAK)
                .append("#")
                .append(event.getMediaJobId());

        if (event.getToStatus() == MediaProcessingJobStatus.COMPLETED
                && event.getDurationSeconds() != null) {
            message.append(" • ")
                    .append(event.getDurationSeconds())
                    .append("s");
        }

        if (event.getToStatus() == MediaProcessingJobStatus.FAILED
                && event.getErrorMessage() != null
                && !event.getErrorMessage().isBlank()) {
            message.append(SECTION_BREAK)
                    .append(shorten(event.getErrorMessage(), 140));
        }

        return message.toString();
    }

    private String taskTitle(MediaJobNotificationEvent event) {
        String status = (
                event.getTaskStatus() == null
                        ? ""
                        : event.getTaskStatus().trim().toUpperCase()
        );
        String base = friendlyTaskName(event.getTaskType());

        return switch (status) {
            case "COMPLETED" -> "✅ " + base + " complete";
            case "FAILED" -> "❌ " + base + " failed";
            case "RETRY" -> "🔁 " + base + " retry";
            case "WAITING" -> "🟠 " + base + " waiting";
            case "QUEUED" -> "🕒 " + base + " queued";
            case "PROCESSING", "STARTED" -> "⚙️ " + base;
            default -> "ℹ️ " + base;
        };
    }

    private String friendlyTaskName(String taskType) {
        if (taskType == null || taskType.isBlank()) {
            return "Task";
        }

        return switch (taskType.trim().toUpperCase()) {
            case "ANIME_ANALYSIS_PROXY" -> "Analysis proxy";
            case "ANIME_AUDIO_PREPROCESSING" -> "Episode audio preprocessing";
            case "ANIME_TRANSCRIPT_VERIFICATION",
                 "ANIME_CAPTION_VALIDATION" -> "Caption validation";
            case "ANIME_VIDEO_PREPROCESSING" -> "Episode video preprocessing";
            case "ANIME_EPISODE_INTELLIGENCE" -> "Episode intelligence";
            case "ANIME_EPISODE_PREPROCESSING" -> "Episode preprocessing";
            case "ANIME_EPISODE_PREPROCESSING_BATCH" -> "Episode preprocessing batch";
            case "ANIME_MOMENT_HOOK_PLANNING" -> "Moment Hook planning";
            case "ANIME_MEDIA_RENDERING" -> "Anime media rendering";
            case "ANIME_EPISODE_WORKFLOW" -> "Anime episode workflow";
            case "WHISPERX_FULL_EPISODE" -> "Episode preprocessing";
            case "WHISPERX_WINDOW" -> "Transcript window";
            case "WHISPERX_CACHE_KEY" -> "Transcript cache check";
            case "SUBTITLE_TRANSCRIPT" -> "Subtitle transcript";
            case "GEMINI_VIDEO_UPLOAD" -> "Analysis video";
            case "LOCAL_EPISODE_INSPECT" -> "Episode inspection";
            case "VISUAL_CONTEXT" -> "Visual review";
            case "SHOT_ANALYSIS" -> "Shot analysis";
            case "REVIEW_ARTIFACT_LIST" -> "Artifact discovery";
            case "REVIEW_ARTIFACT_METADATA" -> "Artifact metadata";
            case "REVIEW_ARTIFACT_FRAMES" -> "Review frames";
            case "REVIEW_ARTIFACT_SHOTS" -> "Review analysis";
            case "GRIDSHARE.WORKER.BOOTSTRAP",
                 "GRIDSHARE.WORKER.BOOTSTRAP-START" -> "GPU setup";
            case "GRIDSHARE.WORKER.UPLOAD-EPISODE" -> "GPU episode upload";
            case "GRIDSHARE.WORKER.BENCHMARK",
                 "GRIDSHARE.WORKER.BENCHMARK-START" -> "GPU preprocessing";
            case "GRIDSHARE.WORKER.FETCH-ARTIFACTS" -> "GPU artifact download";
            case "GRIDSHARE.WORKER.IMPORT-ARTIFACTS" -> "GPU artifact import";
            case "GRIDSHARE.INSTANCE.LAUNCH",
                 "GRIDSHARE.LAUNCH-BEST-GPU" -> "GPU launch";
            case "GRIDSHARE.INSTANCE.STOP" -> "GPU stop";
            default -> taskType
                    .trim()
                    .replace('_', ' ')
                    .replace('.', ' ');
        };
    }

    private String formatElapsed(double seconds) {
        long rounded = Math.max(0L, Math.round(seconds));

        if (rounded < 60) {
            if (seconds < 10.0) {
                return String.format(
                        java.util.Locale.ROOT,
                        "%.1fs",
                        seconds
                );
            }
            return rounded + "s";
        }

        long minutes = rounded / 60;
        long remainingSeconds = rounded % 60;

        if (minutes < 60) {
            return minutes + "m " + remainingSeconds + "s";
        }

        long hours = minutes / 60;
        long remainingMinutes = minutes % 60;
        return hours + "h " + remainingMinutes + "m";
    }

    private String firstNonBlank(String value, String fallback) {
        return value == null || value.isBlank()
                ? fallback
                : value.trim();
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
