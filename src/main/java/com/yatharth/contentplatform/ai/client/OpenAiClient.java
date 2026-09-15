package com.yatharth.contentplatform.ai.client;

import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationException;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.ai.client.dto.openai.OpenAiContent;
import com.yatharth.contentplatform.ai.client.dto.openai.OpenAiOutput;
import com.yatharth.contentplatform.ai.client.dto.openai.OpenAiRequest;
import com.yatharth.contentplatform.ai.client.dto.openai.OpenAiResponse;
import com.yatharth.contentplatform.ai.config.AiProperties;
import lombok.RequiredArgsConstructor;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Component
@RequiredArgsConstructor
public class OpenAiClient implements AiClient {

    private final AiProperties properties;

    private RestClient restClient() {
        return RestClient.builder()
                .baseUrl(properties.baseUrl())
                .build();
    }

    @Override
    public String generate(AiGenerationRequest request) {

        OpenAiRequest requestBody = new OpenAiRequest(
                properties.model(),
                List.of(
                        new OpenAiRequest.InputMessage(
                                "system",
                                request.systemPrompt()
                        ),
                        new OpenAiRequest.InputMessage(
                                "user",
                                request.userPrompt()
                        )
                ),
                new OpenAiRequest.TextConfiguration(
                        new OpenAiRequest.Format(
                                "json_schema",
                                "content_ideas",
                                buildIdeaSchema(),
                                true
                        )
                )
        );

        try {

            OpenAiResponse response = restClient()
                    .post()
                    .uri("/responses")
                    .header(
                            "Authorization",
                            "Bearer " + properties.apiKey()
                    )
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(requestBody)
                    .retrieve()
                    .body(OpenAiResponse.class);

            return extractText(response);

        } catch (Exception exception) {

            throw new AiGenerationException(
                    "Failed to generate content using OpenAI",
                    exception
            );
        }
    }

    private String extractText(OpenAiResponse response) {

        if (response == null || response.output() == null) {
            throw new AiGenerationException(
                    "OpenAI response did not contain output"
            );
        }

        for (OpenAiOutput output : response.output()) {

            if (output.content() == null) {
                continue;
            }

            for (OpenAiContent content : output.content()) {

                if ("output_text".equals(content.type())
                        && content.text() != null
                        && !content.text().isBlank()) {

                    return content.text();
                }
            }
        }

        throw new AiGenerationException(
                "OpenAI response did not contain output text"
        );
    }

    private Map<String, Object> buildIdeaSchema() {

        Map<String, Object> idea = new LinkedHashMap<>();

        idea.put("type", "object");

        idea.put(
                "properties",
                Map.of(
                        "ideas",
                        Map.of(
                                "type", "array",
                                "items", Map.of(
                                        "type", "object",
                                        "properties", Map.of(
                                                "title", Map.of(
                                                        "type", "string"
                                                ),
                                                "hook", Map.of(
                                                        "type", "string"
                                                ),
                                                "angle", Map.of(
                                                        "type", "string"
                                                ),
                                                "description", Map.of(
                                                        "type", "string"
                                                ),
                                                "originalityScore", Map.of(
                                                        "type", "number"
                                                ),
                                                "audienceFitScore", Map.of(
                                                        "type", "number"
                                                ),
                                                "transformationScore", Map.of(
                                                        "type", "number"
                                                )
                                        ),
                                        "required", List.of(
                                                "title",
                                                "hook",
                                                "angle",
                                                "description",
                                                "originalityScore",
                                                "audienceFitScore",
                                                "transformationScore"
                                        ),
                                        "additionalProperties", false
                                )
                        )
                )
        );

        idea.put(
                "required",
                List.of("ideas")
        );

        idea.put(
                "additionalProperties",
                false
        );

        return idea;
    }
}