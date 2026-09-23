package com.yatharth.contentplatform.source.anime;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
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
                Inspection.class
        );
    }

    public Transcript transcript(String relativePath, Integer subtitleStreamIndex) {
        return post(
                "/api/v1/media/local-episode/transcript",
                new TranscriptRequest(relativePath, subtitleStreamIndex),
                Transcript.class
        );
    }

    private <T> T post(String path, Object request, Class<T> responseType) {
        String baseUrl = mediaProperties.getWorker().getBaseUrl();
        if (baseUrl == null || baseUrl.isBlank()) {
            throw new IllegalStateException("media.worker.base-url is not configured");
        }

        try {
            String requestJson = objectMapper.writeValueAsString(request);
            byte[] body = requestJson.getBytes(StandardCharsets.UTF_8);
            String url = baseUrl + path;
            log.info("[ANIME-INGEST] Calling media worker. path={}, bodyBytes={}, request={}",
                    path, body.length, requestJson);
            HttpRequest httpRequest = HttpRequest.newBuilder()
                    .uri(URI.create(url))
                    .version(HttpClient.Version.HTTP_1_1)
                    .timeout(REQUEST_TIMEOUT)
                    .header("Content-Type", "application/json")
                    .header("Accept", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofByteArray(body))
                    .build();
            HttpResponse<byte[]> response = httpClient.send(
                    httpRequest,
                    HttpResponse.BodyHandlers.ofByteArray()
            );
            log.info("[ANIME-INGEST] Media worker responded. path={}, status={}, responseBytes={}",
                    path, response.statusCode(), response.body().length);
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new IllegalStateException(
                        "Media worker returned HTTP " + response.statusCode() + ": "
                                + new String(response.body(), StandardCharsets.UTF_8)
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

    public record Inspection(
            String relativePath,
            double durationSeconds,
            int width,
            int height,
            String frameRate,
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

    public record Cue(double startTimeSeconds, double endTimeSeconds, String text) {
    }
}
