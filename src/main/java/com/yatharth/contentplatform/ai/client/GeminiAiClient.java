package com.yatharth.contentplatform.ai.client;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.*;
import com.yatharth.contentplatform.ai.config.AiProperties;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Primary;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientResponseException;

import java.util.List;
import java.util.Map;

@Component
@Primary
@RequiredArgsConstructor
public class GeminiAiClient implements AiClient {

    private final AiProperties properties;
    private final ObjectMapper objectMapper;
    private final AiRequestLimiter aiRequestLimiter;

    private RestClient restClient() {
        return RestClient.builder()
                .baseUrl(properties.baseUrl())
                .build();
    }

    @Override
    public String generate(AiGenerationRequest request) {

        int maxAttempts = 3;

        for (int attempt = 1; attempt <= maxAttempts; attempt++) {

            try {
                return aiRequestLimiter.execute(
                        () -> generateOnce(request)
                );

            } catch (AiRateLimitException exception) {

                if (attempt == maxAttempts) {
                    throw exception;
                }

                long retryAfterSeconds =
                        Math.max(exception.getRetryAfterSeconds(), 15);

                try {
                    Thread.sleep(retryAfterSeconds * 1000);
                } catch (InterruptedException interruptedException) {
                    Thread.currentThread().interrupt();

                    throw new AiTransientException(
                            "AI retry was interrupted",
                            interruptedException
                    );
                }

            } catch (AiTransientException exception) {

                if (attempt == maxAttempts) {
                    throw exception;
                }

                try {
                    long delaySeconds = Math.min(
                            1L << (attempt - 1),
                            5L
                    );

                    Thread.sleep(delaySeconds * 1000);

                } catch (InterruptedException interruptedException) {
                    Thread.currentThread().interrupt();

                    throw new AiTransientException(
                            "AI retry was interrupted",
                            interruptedException
                    );
                }
            }
        }

        throw new AiGenerationException(
                "AI generation failed after retries"
        );
    }

    private String generateOnce(AiGenerationRequest request) {

        Map<String, Object> requestBody = Map.of(
                "model", properties.model(),
                "system_instruction", request.systemPrompt(),
                "input", request.userPrompt(),
                "response_format", buildResponseFormat(request.responseSchema()),
                "store", false
        );

        try {

            String responseBody = restClient()
                    .post()
                    .uri("/interactions")
                    .header("x-goog-api-key", properties.apiKey())
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(requestBody)
                    .retrieve()
                    .body(String.class);

            JsonNode response = objectMapper.readTree(responseBody);

            return extractText(response);

        } catch (RestClientResponseException exception) {

            HttpStatusCode status = exception.getStatusCode();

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

            throw new AiTransientException(
                    "Failed to communicate with Gemini",
                    exception
            );
        }
    }

    private Map<String, Object> buildResponseFormat(
            Map<String, Object> responseSchema
    ) {
        return Map.of(
                "type", "text",
                "mime_type", "application/json",
                "schema", responseSchema
        );
    }

    private String extractText(JsonNode response) {

        if (response == null) {
            throw new AiGenerationException(
                    "Gemini response was empty"
            );
        }

        JsonNode steps = response.path("steps");

        if (!steps.isArray() || steps.isEmpty()) {
            throw new AiGenerationException(
                    "Gemini response did not contain steps"
            );
        }

        for (int i = steps.size() - 1; i >= 0; i--) {

            JsonNode step = steps.get(i);

            if (!"model_output".equals(step.path("type").asText())) {
                continue;
            }

            JsonNode content = step.path("content");

            if (!content.isArray()) {
                continue;
            }

            for (int j = content.size() - 1; j >= 0; j--) {

                JsonNode contentItem = content.get(j);

                if (!"text".equals(contentItem.path("type").asText())) {
                    continue;
                }

                String text = contentItem.path("text").asText();

                if (!text.isBlank()) {
                    return text;
                }
            }
        }

        throw new AiGenerationException(
                "Gemini response did not contain text output"
        );
    }

}