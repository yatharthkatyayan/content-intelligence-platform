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

    static final int MAX_TELEGRAM_VISIBLE_TEXT_LENGTH = 4000;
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
        payload.put("text", formatTelegramHtml(event));
        payload.put("parse_mode", "HTML");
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

        String message;
        if (kind != null
                && kind != PlatformNotificationKind.MEDIA_JOB) {
            message = formatPlatformMessage(event, kind);
        } else {
            message = formatMediaJobMessage(event);
        }

        return shortenToVisibleLength(
                message,
                MAX_TELEGRAM_VISIBLE_TEXT_LENGTH
        );
    }

    String formatTelegramHtml(MediaJobNotificationEvent event) {
        String message = formatMessage(event);
        int firstBreak = message.indexOf(SECTION_BREAK);

        if (firstBreak < 0) {
            return "<b>" + escapeHtml(message) + "</b>";
        }

        String title = message.substring(0, firstBreak);
        String remainder = message.substring(
                firstBreak + SECTION_BREAK.length()
        );

        return "<b>"
                + escapeHtml(title)
                + "</b>"
                + SECTION_BREAK
                + escapeHtml(remainder);
    }

    private String formatPlatformMessage(
            MediaJobNotificationEvent event,
            PlatformNotificationKind kind
    ) {
        String generatedTitle = switch (kind) {
            case TASK -> taskTitle(event);
            case INFO -> "ℹ️ Update";
            case APPROVAL_REQUIRED -> "🟠 Approval needed";
            case ACTION_REQUIRED -> "🔔 Action needed";
            case ARTIFACT_READY -> "▶️ Short ready";
            case MEDIA_JOB -> "";
        };

        String title = firstNonBlank(event.getTitle(), generatedTitle);
        String body = normalizeBody(event.getMessage());
        String footer = null;

        if (event.getElapsedSeconds() != null
                && event.getElapsedSeconds() >= 0) {
            footer = "⏱ " + formatElapsed(event.getElapsedSeconds());
        }

        return composePlatformMessage(title, body, footer);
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
                    .append(normalizeBody(event.getErrorMessage()));
        }

        return message.toString();
    }

    private String composePlatformMessage(
            String title,
            String body,
            String footer
    ) {
        String normalizedTitle = normalizeTitle(title);
        String normalizedFooter = normalizeBody(footer);

        int fixedLength = normalizedTitle.length();
        if (normalizedFooter != null) {
            fixedLength += SECTION_BREAK.length()
                    + normalizedFooter.length();
        }

        String normalizedBody = normalizeBody(body);
        String fittedBody = null;
        if (normalizedBody != null) {
            int bodyBudget = MAX_TELEGRAM_VISIBLE_TEXT_LENGTH
                    - fixedLength
                    - SECTION_BREAK.length();
            if (bodyBudget > 0) {
                fittedBody = shortenToVisibleLength(
                        normalizedBody,
                        bodyBudget
                );
            }
        }

        StringBuilder message = new StringBuilder(normalizedTitle);
        if (fittedBody != null && !fittedBody.isBlank()) {
            message.append(SECTION_BREAK).append(fittedBody);
        }
        if (normalizedFooter != null) {
            message.append(SECTION_BREAK).append(normalizedFooter);
        }

        return shortenToVisibleLength(
                message.toString(),
                MAX_TELEGRAM_VISIBLE_TEXT_LENGTH
        );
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

    private String normalizeTitle(String value) {
        if (value == null || value.isBlank()) {
            return "ℹ️ Update";
        }
        return value.replaceAll("\\s+", " ").trim();
    }

    private String normalizeBody(String value) {
        if (value == null || value.isBlank()) {
            return null;
        }
        return value
                .replace("\r\n", "\n")
                .replace('\r', '\n')
                .trim();
    }

    private String shortenToVisibleLength(
            String value,
            int maxLength
    ) {
        if (value == null || value.length() <= maxLength) {
            return value;
        }
        if (maxLength <= 3) {
            return value.substring(0, Math.max(0, maxLength));
        }

        int end = maxLength - 3;
        if (end > 0
                && end < value.length()
                && Character.isHighSurrogate(value.charAt(end - 1))
                && Character.isLowSurrogate(value.charAt(end))) {
            end--;
        }

        return value.substring(0, end) + "...";
    }

    private String escapeHtml(String value) {
        return value
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("\"", "&quot;");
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
