package com.yatharth.contentplatform.content.video.quality;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.repository.ScriptRepository;
import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;

@Component
@RequiredArgsConstructor
public class AIVideoQualityEngine implements VideoQualityEngine {

    private final AiClient aiClient;
    private final ScriptRepository scriptRepository;
    private final ObjectMapper objectMapper;

    @Override
    public QualityEvaluationResult evaluate(Video video) {

        Script script =
                scriptRepository
                        .findFirstByIdeaIdOrderByCreatedAtDesc(
                                video.getIdea().getId()
                        )
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Script not found for idea: "
                                                + video.getIdea().getId()
                                )
                        );

        ContentIdea idea = video.getIdea();

        String systemPrompt = """
                You are a professional short-form video quality evaluator.

                Evaluate the content for publication as a YouTube Short.

                Analyze:
                1. Content quality and coherence.
                2. Hook strength.
                3. Audience fit.
                4. Originality and transformation.
                5. Potentially misleading or unsupported claims.
                6. Content and platform risk.
                7. Whether the content provides meaningful value beyond
                   simply reproducing the source material.

                Scores must be from 0 to 100.

                qualityScore:
                Overall quality of the content.

                riskScore:
                Overall publication risk. Higher means more risky.

                reason:
                Concise explanation of the evaluation.

                Return only the requested JSON structure.
                """;

        String userPrompt = """
                Evaluate this video for publication as a YouTube Short.

                VIDEO
                Title: %s
                Duration seconds: %d
                File path: %s

                CONTENT IDEA
                Title: %s
                Hook: %s
                Angle: %s
                Description: %s
                Originality score: %s
                Audience fit score: %s
                Transformation score: %s

                SCRIPT
                Title: %s
                Hook: %s
                Body:
                %s

                Call to action:
                %s

                Estimated duration seconds: %d
                """.formatted(
                video.getTitle(),
                video.getDurationSeconds(),
                video.getFilePath(),

                idea.getTitle(),
                idea.getHook(),
                idea.getAngle(),
                idea.getDescription(),
                valueOrZero(idea.getOriginalityScore()),
                valueOrZero(idea.getAudienceFitScore()),
                valueOrZero(idea.getTransformationScore()),

                script.getTitle(),
                script.getHook(),
                script.getBody(),
                script.getCallToAction(),
                script.getEstimatedDurationSeconds()
        );

        Map<String, Object> responseSchema =
                Map.of(
                        "type", "object",
                        "properties", Map.of(
                                "qualityScore", Map.of(
                                        "type", "number",
                                        "minimum", 0,
                                        "maximum", 100
                                ),
                                "riskScore", Map.of(
                                        "type", "number",
                                        "minimum", 0,
                                        "maximum", 100
                                ),
                                "reason", Map.of(
                                        "type", "string"
                                )
                        ),
                        "required", List.of(
                                "qualityScore",
                                "riskScore",
                                "reason"
                        )
                );

        String response =
                aiClient.generate(
                        new AiGenerationRequest(
                                systemPrompt,
                                userPrompt,
                                responseSchema
                        )
                );

        return parseResponse(response);
    }

    private QualityEvaluationResult parseResponse(
            String response
    ) {

        try {

            JsonNode root =
                    objectMapper.readTree(response);

            double qualityScore =
                    root.path("qualityScore").asDouble(-1);

            double riskScore =
                    root.path("riskScore").asDouble(-1);

            String reason =
                    root.path("reason").asText("");

            if (qualityScore < 0 || qualityScore > 100) {
                throw new IllegalStateException(
                        "AI returned invalid quality score: "
                                + qualityScore
                );
            }

            if (riskScore < 0 || riskScore > 100) {
                throw new IllegalStateException(
                        "AI returned invalid risk score: "
                                + riskScore
                );
            }

            if (reason.isBlank()) {
                throw new IllegalStateException(
                        "AI returned an empty quality evaluation reason"
                );
            }

            boolean approved =
                    qualityScore >= 70.0
                            && riskScore <= 30.0;

            return new QualityEvaluationResult(
                    qualityScore,
                    riskScore,
                    approved,
                    reason
            );

        } catch (JsonProcessingException exception) {

            throw new IllegalStateException(
                    "Failed to parse AI video quality evaluation",
                    exception
            );
        }
    }

    private double valueOrZero(Double value) {
        return value == null ? 0.0 : value;
    }
}