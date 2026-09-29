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

@Component
@RequiredArgsConstructor
@Slf4j
public class AnimeAnalysisProxyMediaClient {

    private static final Duration REQUEST_TIMEOUT = Duration.ofMinutes(30);

    private final MediaProperties mediaProperties;
    private final ObjectMapper objectMapper;
    private final HttpClient httpClient = HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .connectTimeout(Duration.ofSeconds(10))
            .build();

    public AnalysisProxy create(String relativePath) {
        String baseUrl = mediaProperties.getWorker().getBaseUrl();
        if (baseUrl == null || baseUrl.isBlank()) {
            throw new IllegalStateException("media.worker.base-url is not configured");
        }

        String path = "/api/v1/media/local-episode/analysis-proxy";
        try {
            String requestJson = objectMapper.writeValueAsString(
                    new AnalysisProxyRequest(relativePath)
            );
            String url = baseUrl + path;
            log.info(
                    "[ANIME-ANALYSIS-PROXY] Calling media worker. relativePath={}, timeoutSeconds={}",
                    relativePath,
                    REQUEST_TIMEOUT.toSeconds()
            );

            HttpRequest httpRequest = HttpRequest.newBuilder()
                    .uri(URI.create(url))
                    .version(HttpClient.Version.HTTP_1_1)
                    .timeout(REQUEST_TIMEOUT)
                    .header("Content-Type", "application/json")
                    .header("Accept", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(
                            requestJson,
                            StandardCharsets.UTF_8
                    ))
                    .build();

            HttpResponse<byte[]> response = httpClient.send(
                    httpRequest,
                    HttpResponse.BodyHandlers.ofByteArray()
            );

            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                String responseText = new String(
                        response.body(),
                        StandardCharsets.UTF_8
                );
                throw new IllegalStateException(
                        "Media worker returned HTTP " + response.statusCode()
                                + " while creating anime analysis proxy: "
                                + responseText
                );
            }

            AnalysisProxy result = objectMapper.readValue(
                    response.body(),
                    AnalysisProxy.class
            );
            log.info(
                    "[ANIME-ANALYSIS-PROXY] Media worker completed. proxyFileName={}, sizeBytes={}, reusedExisting={}",
                    result.proxyFileName(),
                    result.sizeBytes(),
                    result.reusedExisting()
            );
            return result;
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to serialize anime analysis proxy request",
                    exception
            );
        } catch (IOException exception) {
            throw new IllegalStateException(
                    "Failed to communicate with media worker while creating anime analysis proxy",
                    exception
            );
        } catch (InterruptedException exception) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException(
                    "Anime analysis proxy request was interrupted",
                    exception
            );
        }
    }

    public record AnalysisProxyRequest(String relativePath) {
    }

    public record AnalysisProxy(
            String relativePath,
            String sourceFingerprint,
            String proxyConfigFingerprint,
            String proxyFileName,
            String proxyPath,
            double durationSeconds,
            int width,
            int height,
            long sizeBytes,
            boolean reusedExisting
    ) {
    }
}

