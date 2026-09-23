package com.yatharth.contentplatform.content.video.media;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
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

@Slf4j
@Component
@RequiredArgsConstructor
public class MediaWorkerClient {

    private static final Duration REQUEST_TIMEOUT =
            Duration.ofMinutes(30);

    private final MediaProperties mediaProperties;
    private final ObjectMapper objectMapper;

    private final HttpClient httpClient =
            HttpClient.newBuilder()
                    .version(HttpClient.Version.HTTP_1_1)
                    .connectTimeout(
                            Duration.ofSeconds(10)
                    )
                    .build();

    public MediaWorkerResponse assemble(
            MediaWorkerRequest request
    ) {

        String url =
                mediaProperties
                        .getWorker()
                        .getBaseUrl()
                        + "/api/v1/media/assemble";

        log.info(
                "[MEDIA-WORKER] Submitting normal assembly request to {}",
                url
        );

        return post(
                url,
                request,
                "ASSEMBLE"
        );
    }

    public MediaWorkerResponse renderCreative(
            CreativeRenderRequest request
    ) {

        if (request == null) {
            throw new IllegalArgumentException(
                    "Creative render request is required"
            );
        }

        if (request.scenes() == null
                || request.scenes().isEmpty()) {

            throw new IllegalArgumentException(
                    "Creative render request must contain scenes"
            );
        }

        if (request.outputName() == null
                || request.outputName().isBlank()) {

            throw new IllegalArgumentException(
                    "Creative render request requires outputName"
            );
        }

        String url =
                mediaProperties
                        .getWorker()
                        .getBaseUrl()
                        + "/api/v1/media/render-creative";

        log.info(
                "[MEDIA-WORKER] Submitting creative render. "
                        + "outputName={}, scenes={}, sourceVideoRequired={}, url={}",
                request.outputName(),
                request.scenes().size(),
                request.sourceUrl() != null
                        && !request.sourceUrl().isBlank(),
                url
        );

        return post(
                url,
                request,
                "CREATIVE_RENDER"
        );
    }

    private MediaWorkerResponse post(
            String url,
            Object request,
            String operation
    ) {

        String json =
                serializeRequest(
                        request,
                        operation
                );

        byte[] requestBody =
                json.getBytes(
                        StandardCharsets.UTF_8
                );

        HttpRequest httpRequest =
                HttpRequest.newBuilder()
                        .uri(
                                URI.create(url)
                        )
                        .version(
                                HttpClient.Version.HTTP_1_1
                        )
                        .timeout(
                                REQUEST_TIMEOUT
                        )
                        .header(
                                "Content-Type",
                                "application/json"
                        )
                        .header(
                                "Accept",
                                "application/json"
                        )
                        .POST(
                                HttpRequest.BodyPublishers
                                        .ofByteArray(
                                                requestBody
                                        )
                        )
                        .build();

        long startedAt =
                System.currentTimeMillis();

        log.info(
                "[MEDIA-WORKER] {} call started",
                operation
        );

        try {

            HttpResponse<byte[]> response =
                    httpClient.send(
                            httpRequest,
                            HttpResponse.BodyHandlers
                                    .ofByteArray()
                    );

            long elapsedMillis =
                    System.currentTimeMillis()
                            - startedAt;

            String responseJson =
                    new String(
                            response.body(),
                            StandardCharsets.UTF_8
                    );

            log.info(
                    "[MEDIA-WORKER] {} call completed. "
                            + "status={}, elapsedMs={}",
                    operation,
                    response.statusCode(),
                    elapsedMillis
            );

            if (response.statusCode() < 200
                    || response.statusCode() >= 300) {

                log.error(
                        "[MEDIA-WORKER] {} failed. "
                                + "status={}, response={}",
                        operation,
                        response.statusCode(),
                        responseJson
                );

                throw new IllegalStateException(
                        "Media worker returned HTTP "
                                + response.statusCode()
                                + ": "
                                + responseJson
                );
            }

            MediaWorkerResponse workerResponse =
                    objectMapper.readValue(
                            response.body(),
                            MediaWorkerResponse.class
                    );

            log.info(
                    "[MEDIA-WORKER] {} succeeded. "
                            + "filePath={}, durationSeconds={}",
                    operation,
                    workerResponse.filePath(),
                    workerResponse.durationSeconds()
            );

            return workerResponse;

        } catch (IOException exception) {

            log.error(
                    "[MEDIA-WORKER] {} communication failed",
                    operation,
                    exception
            );

            throw new IllegalStateException(
                    "Failed to communicate with media worker",
                    exception
            );

        } catch (InterruptedException exception) {

            Thread.currentThread()
                    .interrupt();

            log.error(
                    "[MEDIA-WORKER] {} request interrupted",
                    operation,
                    exception
            );

            throw new IllegalStateException(
                    "Media worker request was interrupted",
                    exception
            );
        }
    }

    private String serializeRequest(
            Object request,
            String operation
    ) {

        try {

            String json =
                    objectMapper.writeValueAsString(
                            request
                    );

            log.debug(
                    "[MEDIA-WORKER] {} request JSON={}",
                    operation,
                    json
            );

            return json;

        } catch (JsonProcessingException exception) {

            throw new IllegalStateException(
                    "Failed to serialize media worker request",
                    exception
            );
        }
    }
}