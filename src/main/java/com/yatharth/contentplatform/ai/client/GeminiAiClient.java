package com.yatharth.contentplatform.ai.client;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationException;
import com.yatharth.contentplatform.ai.config.AiProperties;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Primary;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

import java.util.Map;

@Component
@Primary
@RequiredArgsConstructor
public class GeminiAiClient implements AiClient {

    private final AiProperties properties;
    private final ObjectMapper objectMapper;

    private RestClient restClient() {
        return RestClient.builder()
                .baseUrl(properties.baseUrl())
                .build();
    }

    @Override
    public String generate(String systemPrompt, String userPrompt) {

        Map<String, Object> request = Map.of(
                "model", properties.model(),
                "system_instruction", systemPrompt,
                "input", userPrompt,
                "store", false
        );

        try {

            String responseBody = restClient()
                    .post()
                    .uri("/interactions")
                    .header("x-goog-api-key", properties.apiKey())
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(request)
                    .retrieve()
                    .body(String.class);

            JsonNode response = objectMapper.readTree(responseBody);

            return extractText(response);

        } catch (Exception exception) {

            throw new AiGenerationException(
                    "Failed to generate content using Gemini",
                    exception
            );
        }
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