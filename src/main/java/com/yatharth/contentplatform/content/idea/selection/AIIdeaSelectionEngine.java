package com.yatharth.contentplatform.content.idea.selection;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Component
@RequiredArgsConstructor
@Slf4j
public class AIIdeaSelectionEngine implements IdeaSelectionEngine {

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    @Override
    public IdeaSelectionResult select(
            ContentCandidate candidate,
            List<ContentIdea> ideas,
            List<SourceSegment> sourceSegments,
            String niche
    ) {
        if (ideas == null || ideas.isEmpty()) {
            throw new IllegalArgumentException("No ideas available for AI selection");
        }

        if (sourceSegments == null || sourceSegments.isEmpty()) {
            throw new IllegalArgumentException(
                    "No source segments available for AI idea selection"
            );
        }

        SourceContent sourceContent = candidate.getSourceContent();

        String systemPrompt = """
                You are an AI content strategy and editorial selection engine.

                Your job is to select the SINGLE strongest content idea from the
                provided candidates.

                The source video is the factual and conceptual foundation.

                The selected idea MUST:
                - be directly grounded in the source material
                - meaningfully transform the source rather than merely restating it
                - have a strong reason to exist as short-form content
                - fit the requested niche
                - be suitable for the target audience
                - avoid unsupported claims
                - avoid introducing unrelated topics
                - have enough source material to support a future script

                Evaluate every supplied idea before selecting one.

                IMPORTANT:
                - Do not select an idea merely because it has the highest existing score.
                - Existing scores are signals, not the final decision.
                - Use the source transcript to determine actual grounding.
                - Prefer an idea with a strong transformation of the source.
                - The selected idea must be one of the supplied idea IDs.
                - Never invent an idea ID.
                - Select exactly ONE idea.

                Return only the requested JSON structure.
                """;

        String userPrompt = buildUserPrompt(
                candidate,
                sourceContent,
                sourceSegments,
                ideas,
                niche
        );

        Map<String, Object> schema = buildResponseSchema();

        log.info(
                "[AI IDEA SELECTION] STARTED. candidateId={}, sourceContentId={}, ideaCount={}, segmentCount={}",
                candidate.getId(),
                sourceContent.getId(),
                ideas.size(),
                sourceSegments.size()
        );

        AiGenerationRequest request = new AiGenerationRequest(
                systemPrompt,
                userPrompt,
                schema
        );

        String response = aiClient.generate(request);

        try {
            IdeaSelectionResult result = parseResponse(response, ideas);

            log.info(
                    "[AI IDEA SELECTION] COMPLETED. candidateId={}, selectedIdeaId={}, evaluationCount={}",
                    candidate.getId(),
                    result.selectedIdeaId(),
                    result.evaluations().size()
            );

            return result;

        } catch (Exception e) {
            log.error(
                    "[AI IDEA SELECTION] INVALID RESPONSE. candidateId={}, response={}",
                    candidate.getId(),
                    response,
                    e
            );

            throw new IllegalStateException(
                    "AI returned an invalid idea selection response",
                    e
            );
        }
    }

    private String buildUserPrompt(
            ContentCandidate candidate,
            SourceContent sourceContent,
            List<SourceSegment> sourceSegments,
            List<ContentIdea> ideas,
            String niche
    ) {
        StringBuilder prompt = new StringBuilder();

        prompt.append("""
                Select the best content idea for transformation into a short-form video.

                CHANNEL / NICHE
                """);

        prompt.append("Niche: ").append(niche).append("\n\n");

        prompt.append("""
                SOURCE VIDEO
                """);

        appendField(prompt, "Source Content ID", sourceContent.getId());
        appendField(prompt, "Title", sourceContent.getTitle());
        appendField(prompt, "Description", sourceContent.getDescription());
        appendField(prompt, "Author", sourceContent.getAuthorName());
        appendField(prompt, "URL", sourceContent.getUrl());
        appendField(prompt, "Published At", sourceContent.getPublishedAt());
        appendField(prompt, "Duration Seconds", sourceContent.getDurationSeconds());
        appendField(prompt, "Views", sourceContent.getViewCount());
        appendField(prompt, "Likes", sourceContent.getLikeCount());
        appendField(prompt, "Comments", sourceContent.getCommentCount());

        prompt.append("\nCANDIDATE ANALYSIS\n");

        appendField(prompt, "Candidate ID", candidate.getId());
        appendField(prompt, "Opportunity Score", candidate.getOpportunityScore());
        appendField(prompt, "Virality Score", candidate.getViralityScore());
        appendField(prompt, "Audience Fit Score", candidate.getAudienceFitScore());
        appendField(prompt, "Freshness Score", candidate.getFreshnessScore());
        appendField(prompt, "Topic Relevance Score", candidate.getTopicRelevanceScore());
        appendField(
                prompt,
                "Transformation Potential Score",
                candidate.getTransformationPotentialScore()
        );
        appendField(prompt, "Novelty Score", candidate.getNoveltyScore());
        appendField(prompt, "Risk Penalty", candidate.getRiskPenalty());

        prompt.append("\nSOURCE TRANSCRIPT SEGMENTS\n");

        for (SourceSegment segment : sourceSegments) {
            prompt.append("SEGMENT ID: ")
                    .append(segment.getId())
                    .append("\n");

            prompt.append("INDEX: ")
                    .append(segment.getSegmentIndex())
                    .append("\n");

            prompt.append("TIME: ")
                    .append(segment.getStartTimeSeconds())
                    .append("s - ")
                    .append(segment.getEndTimeSeconds())
                    .append("s\n");

            prompt.append("TEXT: ")
                    .append(segment.getText())
                    .append("\n\n");
        }

        prompt.append("GENERATED IDEAS\n");

        for (ContentIdea idea : ideas) {
            prompt.append("\nIDEA ID: ")
                    .append(idea.getId())
                    .append("\n");

            appendField(prompt, "Title", idea.getTitle());
            appendField(prompt, "Hook", idea.getHook());
            appendField(prompt, "Angle", idea.getAngle());
            appendField(prompt, "Description", idea.getDescription());
            appendField(prompt, "Existing Originality Score", idea.getOriginalityScore());
            appendField(prompt, "Existing Audience Fit Score", idea.getAudienceFitScore());
            appendField(prompt, "Existing Transformation Score", idea.getTransformationScore());
        }

        prompt.append("""
                
                SELECTION TASK

                Evaluate every idea against:
                1. Source grounding
                2. Originality
                3. Audience fit
                4. Transformation value
                5. Short-form potential
                6. Availability of supporting source material
                7. Risk of unsupported claims

                Select exactly one idea.

                The overall score is your editorial assessment and does not need
                to follow a fixed mathematical formula.

                Return evaluations for all supplied ideas and then select one idea ID.
                """);

        return prompt.toString();
    }

    private void appendField(
            StringBuilder builder,
            String name,
            Object value
    ) {
        builder.append(name)
                .append(": ")
                .append(value == null ? "N/A" : value)
                .append("\n");
    }

    private Map<String, Object> buildResponseSchema() {
        Map<String, Object> evaluationProperties = new LinkedHashMap<>();

        evaluationProperties.put(
                "ideaId",
                Map.of(
                        "type", "integer"
                )
        );

        evaluationProperties.put(
                "sourceGroundingScore",
                Map.of(
                        "type", "number",
                        "minimum", 0,
                        "maximum", 100
                )
        );

        evaluationProperties.put(
                "originalityScore",
                Map.of(
                        "type", "number",
                        "minimum", 0,
                        "maximum", 100
                )
        );

        evaluationProperties.put(
                "audienceFitScore",
                Map.of(
                        "type", "number",
                        "minimum", 0,
                        "maximum", 100
                )
        );

        evaluationProperties.put(
                "transformationScore",
                Map.of(
                        "type", "number",
                        "minimum", 0,
                        "maximum", 100
                )
        );

        evaluationProperties.put(
                "overallScore",
                Map.of(
                        "type", "number",
                        "minimum", 0,
                        "maximum", 100
                )
        );

        evaluationProperties.put(
                "reason",
                Map.of(
                        "type", "string"
                )
        );

        Map<String, Object> evaluationSchema = new LinkedHashMap<>();
        evaluationSchema.put("type", "object");
        evaluationSchema.put("properties", evaluationProperties);
        evaluationSchema.put(
                "required",
                List.of(
                        "ideaId",
                        "sourceGroundingScore",
                        "originalityScore",
                        "audienceFitScore",
                        "transformationScore",
                        "overallScore",
                        "reason"
                )
        );
        evaluationSchema.put("additionalProperties", false);

        Map<String, Object> rootProperties = new LinkedHashMap<>();

        rootProperties.put(
                "selectedIdeaId",
                Map.of(
                        "type", "integer"
                )
        );

        rootProperties.put(
                "evaluations",
                Map.of(
                        "type", "array",
                        "items", evaluationSchema,
                        "minItems", 1
                )
        );

        Map<String, Object> schema = new LinkedHashMap<>();

        schema.put("type", "object");
        schema.put("properties", rootProperties);
        schema.put(
                "required",
                List.of(
                        "selectedIdeaId",
                        "evaluations"
                )
        );
        schema.put("additionalProperties", false);

        return schema;
    }

    private IdeaSelectionResult parseResponse(
            String response,
            List<ContentIdea> ideas
    ) throws Exception {

        JsonNode root = objectMapper.readTree(response);

        if (!root.has("selectedIdeaId")) {
            throw new IllegalStateException(
                    "AI response does not contain selectedIdeaId"
            );
        }

        Long selectedIdeaId =
                root.get("selectedIdeaId").asLong();

        boolean selectedIdeaExists =
                ideas.stream()
                        .anyMatch(idea -> idea.getId().equals(selectedIdeaId));

        if (!selectedIdeaExists) {
            throw new IllegalStateException(
                    "AI selected an idea that was not supplied: "
                            + selectedIdeaId
            );
        }

        JsonNode evaluationsNode = root.get("evaluations");

        if (evaluationsNode == null || !evaluationsNode.isArray()) {
            throw new IllegalStateException(
                    "AI response does not contain evaluations"
            );
        }

        List<IdeaSelectionResult.IdeaEvaluation> evaluations =
                new ArrayList<>();

        for (JsonNode evaluation : evaluationsNode) {

            Long ideaId = evaluation.get("ideaId").asLong();

            boolean knownIdea =
                    ideas.stream()
                            .anyMatch(idea -> idea.getId().equals(ideaId));

            if (!knownIdea) {
                throw new IllegalStateException(
                        "AI evaluated an unknown idea: " + ideaId
                );
            }

            evaluations.add(
                    new IdeaSelectionResult.IdeaEvaluation(
                            ideaId,
                            evaluation.get("sourceGroundingScore").asDouble(),
                            evaluation.get("originalityScore").asDouble(),
                            evaluation.get("audienceFitScore").asDouble(),
                            evaluation.get("transformationScore").asDouble(),
                            evaluation.get("overallScore").asDouble(),
                            evaluation.get("reason").asText()
                    )
            );
        }

        return new IdeaSelectionResult(
                selectedIdeaId,
                evaluations
        );
    }
}