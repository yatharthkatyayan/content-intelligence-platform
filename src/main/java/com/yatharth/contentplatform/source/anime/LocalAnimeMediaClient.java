package com.yatharth.contentplatform.source.anime;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiRateLimitException;
import com.yatharth.contentplatform.ai.AiTransientException;
import com.yatharth.contentplatform.content.video.config.MediaProperties;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;

@Component
@RequiredArgsConstructor
@Slf4j
public class LocalAnimeMediaClient {

    private static final Duration REQUEST_TIMEOUT = Duration.ofMinutes(5);
    private static final Duration SHOT_ANALYSIS_TIMEOUT = Duration.ofMinutes(10);
    private static final Duration TRANSCRIPTION_TIMEOUT = Duration.ofHours(2);
    private static final Duration GEMINI_VIDEO_UPLOAD_TIMEOUT = Duration.ofHours(2);

    private final MediaProperties mediaProperties;
    private final ObjectMapper objectMapper;
    private final HttpClient httpClient = HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .connectTimeout(Duration.ofSeconds(10))
            .build();

    public Inspection inspect(String relativePath) {
        return post(
                "/api/v1/media/local-episode/inspect",
                new EpisodeRequest(relativePath),
                Inspection.class,
                REQUEST_TIMEOUT
        );
    }

    public Transcript transcript(String relativePath, Integer subtitleStreamIndex) {
        return post(
                "/api/v1/media/local-episode/transcript",
                new TranscriptRequest(relativePath, subtitleStreamIndex),
                Transcript.class,
                REQUEST_TIMEOUT
        );
    }

    public DubTranscriptCacheKey dubTranscriptCacheKey(String relativePath) {
        return post(
                "/api/v1/media/local-episode/dub-transcript/cache-key",
                new EpisodeRequest(relativePath),
                DubTranscriptCacheKey.class,
                REQUEST_TIMEOUT
        );
    }

    public ShotAnalysis shotAnalysis(
            String relativePath,
            List<ShotAnalysisSceneRequest> scenes
    ) {
        return post(
                "/api/v1/media/local-episode/shot-analysis",
                new ShotAnalysisRequest(relativePath, scenes),
                ShotAnalysis.class,
                SHOT_ANALYSIS_TIMEOUT
        );
    }

    public VisualContext visualContext(
            String relativePath,
            double startTimeSeconds,
            double endTimeSeconds,
            int maxSamples
    ) {
        return post(
                "/api/v1/media/local-episode/visual-context",
                new VisualContextRequest(
                        relativePath,
                        startTimeSeconds,
                        endTimeSeconds,
                        maxSamples
                ),
                VisualContext.class,
                REQUEST_TIMEOUT
        );
    }

    public DubTranscript dubTranscriptFullEpisode(
            String relativePath,
            Integer audioStreamIndex,
            String language
    ) {
        return post(
                "/api/v1/media/local-episode/dub-transcript",
                new DubTranscriptRequest(
                        relativePath,
                        audioStreamIndex,
                        language
                ),
                DubTranscript.class,
                TRANSCRIPTION_TIMEOUT
        );
    }

    public DubTranscript dubTranscriptWindow(
            String relativePath,
            Integer audioStreamIndex,
            String language,
            double startTimeSeconds,
            double endTimeSeconds
    ) {
        return post(
                "/api/v1/media/local-episode/dub-transcript/window",
                new DubTranscriptWindowRequest(
                        relativePath,
                        audioStreamIndex,
                        language,
                        startTimeSeconds,
                        endTimeSeconds
                ),
                DubTranscript.class,
                TRANSCRIPTION_TIMEOUT
        );
    }

    public GeminiVideoUpload geminiVideoUpload(String relativePath) {
        return post(
                "/api/v1/media/local-episode/gemini-video",
                new EpisodeRequest(relativePath),
                GeminiVideoUpload.class,
                GEMINI_VIDEO_UPLOAD_TIMEOUT
        );
    }

    private <T> T post(
            String path,
            Object request,
            Class<T> responseType,
            Duration timeout
    ) {
        String baseUrl = mediaProperties.getWorker().getBaseUrl();
        if (baseUrl == null || baseUrl.isBlank()) {
            throw new IllegalStateException("media.worker.base-url is not configured");
        }

        try {
            String requestJson = objectMapper.writeValueAsString(request);
            byte[] body = requestJson.getBytes(StandardCharsets.UTF_8);
            String url = baseUrl + path;
            log.info(
                    "[ANIME-MEDIA] Calling media worker. path={}, bodyBytes={}, timeoutSeconds={}, request={}",
                    path,
                    body.length,
                    timeout.toSeconds(),
                    requestJson
            );

            HttpRequest httpRequest = HttpRequest.newBuilder()
                    .uri(URI.create(url))
                    .version(HttpClient.Version.HTTP_1_1)
                    .timeout(timeout)
                    .header("Content-Type", "application/json")
                    .header("Accept", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofByteArray(body))
                    .build();

            HttpResponse<byte[]> response = httpClient.send(
                    httpRequest,
                    HttpResponse.BodyHandlers.ofByteArray()
            );

            log.info(
                    "[ANIME-MEDIA] Media worker responded. path={}, status={}, responseBytes={}",
                    path,
                    response.statusCode(),
                    response.body().length
            );

            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                String responseText = new String(
                        response.body(),
                        StandardCharsets.UTF_8
                );

                if (path.endsWith("/gemini-video")) {
                    if (response.statusCode() == 429) {
                        throw new AiRateLimitException(
                                "Gemini Files API rate limit exceeded while uploading episode video",
                                30,
                                null
                        );
                    }
                    if (response.statusCode() == 503 || response.statusCode() == 504) {
                        throw new AiTransientException(
                                "Gemini Files API temporarily unavailable or still processing the episode video"
                                        + ": " + responseText
                        );
                    }
                }

                throw new IllegalStateException(
                        "Media worker returned HTTP " + response.statusCode() + ": "
                                + responseText
                );
            }

            return objectMapper.readValue(response.body(), responseType);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException("Failed to serialize local anime request", exception);
        } catch (IOException exception) {
            throw new IllegalStateException("Failed to communicate with media worker", exception);
        } catch (InterruptedException exception) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Media worker request was interrupted", exception);
        }
    }

    public record EpisodeRequest(String relativePath) {
    }

    public record TranscriptRequest(String relativePath, Integer subtitleStreamIndex) {
    }

    public record ShotAnalysisRequest(
            String relativePath,
            List<ShotAnalysisSceneRequest> scenes
    ) {
    }

    public record ShotAnalysisSceneRequest(
            int sceneOrder,
            double startTimeSeconds,
            double endTimeSeconds
    ) {
    }

    public record VisualContextRequest(
            String relativePath,
            double startTimeSeconds,
            double endTimeSeconds,
            int maxSamples
    ) {
    }

    public record DubTranscriptRequest(
            String relativePath,
            Integer audioStreamIndex,
            String language
    ) {
    }

    public record DubTranscriptWindowRequest(
            String relativePath,
            Integer audioStreamIndex,
            String language,
            double startTimeSeconds,
            double endTimeSeconds
    ) {
    }

    public record Inspection(
            String relativePath,
            double durationSeconds,
            int width,
            int height,
            String frameRate,
            String sourceFingerprint,
            String transcriptionConfigFingerprint,
            List<Track> tracks
    ) {
    }

    public record Track(
            int index,
            String type,
            String codec,
            String language,
            String title
    ) {
    }

    public record Transcript(
            String relativePath,
            int subtitleStreamIndex,
            String language,
            String title,
            List<Cue> cues
    ) {
    }

    public record DubTranscriptCacheKey(
            String relativePath,
            String sourceFingerprint,
            String transcriptionConfigFingerprint,
            String provider,
            boolean fullEpisodePreferred
    ) {
    }

    public record DubTranscript(
            String relativePath,
            String sourceFingerprint,
            String transcriptionConfigFingerprint,
            Double windowStartTimeSeconds,
            Double windowEndTimeSeconds,
            int audioStreamIndex,
            String language,
            String engine,
            String model,
            String text,
            List<AlignedWord> words
    ) {
    }

    public record GeminiVideoUpload(
            String relativePath,
            String sourceFingerprint,
            double episodeDurationSeconds,
            String geminiFileName,
            String geminiVideoUri,
            String mimeType,
            String state,
            String expirationTime,
            Long sizeBytes
    ) {
    }

    public record ShotAnalysis(
            String relativePath,
            List<ShotEdit> edits
    ) {
    }

    public record VisualContext(
            String relativePath,
            List<VisualSample> samples
    ) {
    }

    public record VisualSample(
            double shotStartTimeSeconds,
            double shotEndTimeSeconds,
            double sampleTimeSeconds,
            String mimeType,
            String base64Data
    ) {
    }

    public record ShotEdit(
            int sceneOrder,
            double startTimeSeconds,
            double endTimeSeconds,
            String framing,
            String motion,
            Integer faceCount,
            Double focusX,
            Double confidence
    ) {
    }

    public record Cue(
            double startTimeSeconds,
            double endTimeSeconds,
            String text
    ) {
    }

    public record AlignedWord(
            int wordIndex,
            String text,
            double startTimeSeconds,
            double endTimeSeconds,
            Double confidence
    ) {
    }
}

