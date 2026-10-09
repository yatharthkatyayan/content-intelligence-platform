package com.yatharth.contentplatform.content.video.media;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonNode;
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
import java.util.Map;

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

    /**
     * Read-only reconciliation for a versioned creative output following a
     * failed/lost worker response. Never treats mere file existence as success:
     * the local worker must independently ffprobe the complete MP4.
     *
     * The caller must verify that outputName includes the persisted render
     * revision prefix before using this method.
     */
    public MediaWorkerResponse inspectExistingCreativeRender(
            CreativeRenderRequest request
    ) {
        if (request == null || request.outputName() == null
                || !request.outputName().matches("[A-Za-z0-9][A-Za-z0-9._-]*\\.mp4")) {
            return null;
        }

        try {
            String url = mediaProperties.getWorker().getBaseUrl()
                    + "/api/v1/media/review/metadata";
            String json = objectMapper.writeValueAsString(Map.of(
                    "artifactType", "GENERATED_VIDEO",
                    "artifactId", request.outputName()
            ));
            HttpRequest inspection = HttpRequest.newBuilder()
                    .uri(URI.create(url))
                    .version(HttpClient.Version.HTTP_1_1)
                    .timeout(Duration.ofSeconds(45))
                    .header("Content-Type", "application/json")
                    .header("Accept", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(json))
                    .build();
            HttpResponse<byte[]> response = httpClient.send(
                    inspection,
                    HttpResponse.BodyHandlers.ofByteArray()
            );
            if (response.statusCode() != 200) {
                return null;
            }

            JsonNode metadata = objectMapper.readTree(response.body());
            int width = "PREMIUM_4K_CAS018".equals(request.renderProfile())
                    ? 2160 : 1080;
            int height = width == 2160 ? 3840 : 1920;
            double duration = metadata.path("durationSeconds").asDouble(-1);
            double videoDuration = metadata.path("videoStreamDurationSeconds").asDouble(-1);
            double audioDuration = metadata.path("audioStreamDurationSeconds").asDouble(-1);
            if (!"GENERATED_VIDEO".equals(metadata.path("artifactType").asText())
                    || !request.outputName().equals(metadata.path("artifactId").asText())
                    || metadata.path("sizeBytes").asLong(0) <= 0
                    || metadata.path("width").asInt() != width
                    || metadata.path("height").asInt() != height
                    || !request.outputFrameRate().equals(metadata.path("frameRate").asText())
                    || !metadata.path("audioPresent").asBoolean(false)
                    || !Double.isFinite(duration) || duration <= 0 || duration > 180
                    || !Double.isFinite(videoDuration) || videoDuration <= 0
                    || !Double.isFinite(audioDuration) || audioDuration <= 0
                    || Math.abs(videoDuration - audioDuration) > 1.0
                    || Math.abs(duration - videoDuration) > 1.0) {
                log.warn(
                        "[MEDIA-WORKER] Existing creative output rejected by "
                                + "strict stream validation, outputName={}",
                        request.outputName()
                );
                return null;
            }

            log.info(
                    "[MEDIA-WORKER] Reconciled complete existing creative MP4 "
                            + "after a previous attempt: outputName={}, duration={}",
                    request.outputName(), duration
            );
            return new MediaWorkerResponse(
                    "generated/videos/" + request.outputName(),
                    (int) Math.round(duration)
            );
        } catch (InterruptedException exception) {
            Thread.currentThread().interrupt();
            return null;
        } catch (Exception exception) {
            log.warn(
                    "[MEDIA-WORKER] Existing-render inspection unavailable; "
                            + "normal retry behavior remains, outputName={}, error={}",
                    request.outputName(), exception.toString()
            );
            return null;
        }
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

                throw new MediaWorkerHttpException(
                        response.statusCode(),
                        responseJson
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