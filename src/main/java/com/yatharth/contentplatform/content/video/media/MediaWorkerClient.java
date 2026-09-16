package com.yatharth.contentplatform.content.video.media;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.video.config.MediaProperties;
import lombok.RequiredArgsConstructor;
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
public class MediaWorkerClient {

    private final MediaProperties mediaProperties;
    private final ObjectMapper objectMapper;

    private final HttpClient httpClient =
            HttpClient.newBuilder()
                    .version(HttpClient.Version.HTTP_1_1)
                    .connectTimeout(Duration.ofSeconds(10))
                    .build();

    public MediaWorkerResponse assemble(
            MediaWorkerRequest request
    ) {

        final String json;

        try {
            json = objectMapper.writeValueAsString(request);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to serialize media worker request",
                    exception
            );
        }

        System.out.println(
                "MEDIA WORKER REQUEST JSON = " + json
        );

        String url =
                mediaProperties.getWorker().getBaseUrl()
                        + "/api/v1/media/assemble";

        byte[] requestBody =
                json.getBytes(StandardCharsets.UTF_8);

        HttpRequest httpRequest =
                HttpRequest.newBuilder()
                        .uri(URI.create(url))
                        .version(HttpClient.Version.HTTP_1_1)
                        .timeout(Duration.ofMinutes(10))
                        .header(
                                "Content-Type",
                                "application/json"
                        )
                        .header(
                                "Accept",
                                "application/json"
                        )
                        .POST(
                                HttpRequest.BodyPublishers.ofByteArray(
                                        requestBody
                                )
                        )
                        .build();

        System.out.println(
                "MEDIA WORKER CALL STARTED. URL = " + url
        );

        try {

            HttpResponse<byte[]> response =
                    httpClient.send(
                            httpRequest,
                            HttpResponse.BodyHandlers.ofByteArray()
                    );

            System.out.println(
                    "MEDIA WORKER CALL COMPLETED. STATUS = "
                            + response.statusCode()
            );

            byte[] responseBody =
                    response.body();

            String responseJson =
                    new String(
                            responseBody,
                            StandardCharsets.UTF_8
                    );

            System.out.println(
                    "MEDIA WORKER RESPONSE = "
                            + responseJson
            );

            if (response.statusCode() < 200
                    || response.statusCode() >= 300) {

                throw new IllegalStateException(
                        "Media worker returned HTTP "
                                + response.statusCode()
                                + ": "
                                + responseJson
                );
            }

            return objectMapper.readValue(
                    responseBody,
                    MediaWorkerResponse.class
            );

        } catch (IOException exception) {

            throw new IllegalStateException(
                    "Failed to communicate with media worker",
                    exception
            );

        } catch (InterruptedException exception) {

            Thread.currentThread().interrupt();

            throw new IllegalStateException(
                    "Media worker request was interrupted",
                    exception
            );
        }
    }
}