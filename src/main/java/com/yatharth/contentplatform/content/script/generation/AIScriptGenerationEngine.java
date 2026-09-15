package com.yatharth.contentplatform.content.script.generation;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;

@Component
@RequiredArgsConstructor
public class AIScriptGenerationEngine implements ScriptGenerationEngine {

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    @Override
    public ScriptGenerationResult generate(ContentIdea idea) {

        String systemPrompt = """
                You are an expert short-form video script writer.

                Create an original YouTube Shorts script based on the supplied content idea.

                Requirements:
                - Write for an English-speaking audience.
                - Make the first sentence immediately attention-grabbing.
                - Do not copy wording from the source material.
                - Add meaningful transformation and original framing.
                - Keep the script concise and engaging.
                - Use natural spoken English.
                - Avoid unsupported factual claims.
                - Do not use markdown.
                - Return only the requested JSON structure.
                """;

        String userPrompt = """
                Generate a YouTube Shorts script for the following content idea.

                Idea title:
                %s

                Hook:
                %s

                Angle:
                %s

                Description:
                %s

                Originality score:
                %s

                Audience fit score:
                %s

                Transformation score:
                %s

                Target format:
                YouTube Short
                """.formatted(
                idea.getTitle(),
                idea.getHook(),
                idea.getAngle(),
                idea.getDescription(),
                idea.getOriginalityScore(),
                idea.getAudienceFitScore(),
                idea.getTransformationScore()
        );

        AiGenerationRequest request = new AiGenerationRequest(
                systemPrompt,
                userPrompt,
                buildResponseSchema()
        );

        String response = aiClient.generate(request);

        try {
            AIScript script = objectMapper.readValue(
                    response,
                    AIScript.class
            );

            return new ScriptGenerationResult(script);

        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to parse AI-generated script",
                    exception
            );
        }
    }

    private Map<String, Object> buildResponseSchema() {

        return Map.of(
                "type", "object",
                "properties", Map.of(
                        "title", Map.of(
                                "type", "string"
                        ),
                        "hook", Map.of(
                                "type", "string"
                        ),
                        "body", Map.of(
                                "type", "string"
                        ),
                        "callToAction", Map.of(
                                "type", "string"
                        ),
                        "estimatedDurationSeconds", Map.of(
                                "type", "integer"
                        )
                ),
                "required", List.of(
                        "title",
                        "hook",
                        "body",
                        "callToAction",
                        "estimatedDurationSeconds"
                )
        );
    }
}