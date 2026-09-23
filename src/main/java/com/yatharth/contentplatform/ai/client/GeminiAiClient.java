package com.yatharth.contentplatform.ai.client;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationException;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.ai.AiImageInput;
import com.yatharth.contentplatform.ai.AiRateLimitException;
import com.yatharth.contentplatform.ai.AiRequestLimiter;
import com.yatharth.contentplatform.ai.AiTransientException;
import com.yatharth.contentplatform.ai.config.AiProperties;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Primary;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientResponseException;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

@Component
@Primary
@RequiredArgsConstructor
public class GeminiAiClient implements AiClient {

    private static final Duration CONNECT_TIMEOUT =
            Duration.ofSeconds(30);

    private static final Duration READ_TIMEOUT =
            Duration.ofMinutes(5);

    private static final int MAX_ATTEMPTS = 3;

    private final AiProperties properties;
    private final ObjectMapper objectMapper;
    private final AiRequestLimiter aiRequestLimiter;

    private RestClient restClient() {

        return RestClient.builder()
                .baseUrl(properties.baseUrl())
                .requestFactory(
                        new org.springframework.http.client.SimpleClientHttpRequestFactory() {{
                            setConnectTimeout(CONNECT_TIMEOUT);
                            setReadTimeout(READ_TIMEOUT);
                        }}
                )
                .build();
    }

    @Override
    public String generate(AiGenerationRequest request) {

        System.out.println(
                "[AI] GENERATION STARTED. MODEL = "
                        + properties.model()
        );

        for (int attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {

            System.out.println(
                    "[AI] ATTEMPT "
                            + attempt
                            + "/"
                            + MAX_ATTEMPTS
            );

            try {

                String result =
                        aiRequestLimiter.execute(
                                () -> generateOnce(request)
                        );

                System.out.println(
                        "[AI] GENERATION COMPLETED. ATTEMPT = "
                                + attempt
                );

                return result;

            } catch (AiRateLimitException exception) {

                System.out.println(
                        "[AI] RATE LIMITED. ATTEMPT = "
                                + attempt
                                + ", RETRY AFTER = "
                                + exception.getRetryAfterSeconds()
                                + "s"
                );

                if (attempt == MAX_ATTEMPTS) {
                    throw exception;
                }

                long retryAfterSeconds =
                        Math.max(
                                exception.getRetryAfterSeconds(),
                                15
                        );

                sleepSeconds(retryAfterSeconds);

            } catch (AiTransientException exception) {

                System.out.println(
                        "[AI] TRANSIENT FAILURE. ATTEMPT = "
                                + attempt
                );

                if (attempt == MAX_ATTEMPTS) {
                    throw exception;
                }

                long delaySeconds =
                        Math.min(
                                1L << (attempt - 1),
                                5L
                        );

                sleepSeconds(delaySeconds);

            }
        }

        throw new AiGenerationException(
                "AI generation failed after retries"
        );
    }

    private String generateOnce(
            AiGenerationRequest request
    ) {

        Map<String, Object> requestBody =
                Map.of(
                        "model",
                        properties.model(),

                        "system_instruction",
                        request.systemPrompt(),

                        "input",
                        buildInput(request),

                        "response_format",
                        buildResponseFormat(
                                request.responseSchema()
                        ),

                        "store",
                        false
                );

        System.out.println(
                "[AI] REQUEST STARTED. ENDPOINT = /interactions"
        );

        long startTime =
                System.currentTimeMillis();

        try {

            String responseBody =
                    restClient()
                            .post()
                            .uri("/interactions")
                            .header(
                                    "x-goog-api-key",
                                    properties.apiKey()
                            )
                            .contentType(
                                    MediaType.APPLICATION_JSON
                            )
                            .body(requestBody)
                            .retrieve()
                            .body(String.class);

            long elapsed =
                    System.currentTimeMillis()
                            - startTime;

            System.out.println(
                    "[AI] REQUEST COMPLETED IN "
                            + elapsed
                            + " ms"
            );

            JsonNode response =
                    objectMapper.readTree(responseBody);

            return extractText(response);

        } catch (RestClientResponseException exception) {

            HttpStatusCode status =
                    exception.getStatusCode();

            System.out.println(
                    "[AI] HTTP ERROR. STATUS = "
                            + status.value()
            );

            if (status.value() == 429) {

                throw new AiRateLimitException(
                        "Gemini API rate limit exceeded",
                        15,
                        exception
                );
            }

            if (status.is5xxServerError()) {

                throw new AiTransientException(
                        "Gemini API temporarily unavailable",
                        exception
                );
            }

            throw new AiGenerationException(
                    "Gemini API request failed",
                    exception
            );

        } catch (AiGenerationException exception) {

            throw exception;

        } catch (Exception exception) {

            System.out.println(
                    "[AI] REQUEST FAILED: "
                            + exception.getClass().getSimpleName()
                            + " - "
                            + exception.getMessage()
            );

            throw new AiTransientException(
                    "Failed to communicate with Gemini",
                    exception
            );
        }
    }

    private Object buildInput(
            AiGenerationRequest request
    ) {

        if (request.imageInputs() == null
                || request.imageInputs().isEmpty()) {

            return request.userPrompt();
        }

        List<Map<String, Object>> input =
                new ArrayList<>();

        input.add(
                Map.of(
                        "type",
                        "text",
                        "text",
                        request.userPrompt()
                )
        );

        for (AiImageInput imageInput :
                request.imageInputs()) {

            if (imageInput.label() != null
                    && !imageInput.label().isBlank()) {

                input.add(
                        Map.of(
                                "type",
                                "text",
                                "text",
                                "IMAGE LABEL: "
                                        + imageInput.label()
                        )
                );
            }

            input.add(
                    Map.of(
                            "type",
                            "image",
                            "mime_type",
                            imageInput.mimeType(),
                            "data",
                            imageInput.base64Data(),
                            "resolution",
                            "low"
                    )
            );
        }

        return List.copyOf(input);
    }

    private Map<String, Object> buildResponseFormat(
            Map<String, Object> responseSchema
    ) {

        return Map.of(
                "type",
                "text",

                "mime_type",
                "application/json",

                "schema",
                responseSchema
        );
    }

    private String extractText(
            JsonNode response
    ) {

        if (response == null) {

            throw new AiGenerationException(
                    "Gemini response was empty"
            );
        }

        JsonNode steps =
                response.path("steps");

        if (!steps.isArray() || steps.isEmpty()) {

            throw new AiGenerationException(
                    "Gemini response did not contain steps"
            );
        }

        for (
                int i = steps.size() - 1;
                i >= 0;
                i--
        ) {

            JsonNode step =
                    steps.get(i);

            if (
                    !"model_output".equals(
                            step.path("type").asText()
                    )
            ) {
                continue;
            }

            JsonNode content =
                    step.path("content");

            if (!content.isArray()) {
                continue;
            }

            for (
                    int j = content.size() - 1;
                    j >= 0;
                    j--
            ) {

                JsonNode contentItem =
                        content.get(j);

                if (
                        !"text".equals(
                                contentItem
                                        .path("type")
                                        .asText()
                        )
                ) {
                    continue;
                }

                String text =
                        contentItem
                                .path("text")
                                .asText();

                if (!text.isBlank()) {
                    return text;
                }
            }
        }

        throw new AiGenerationException(
                "Gemini response did not contain text output"
        );
    }

    private void sleepSeconds(
            long seconds
    ) {

        try {

            Thread.sleep(
                    seconds * 1000
            );

        } catch (InterruptedException exception) {

            Thread.currentThread().interrupt();

            throw new AiTransientException(
                    "AI retry was interrupted",
                    exception
            );
        }
    }
}