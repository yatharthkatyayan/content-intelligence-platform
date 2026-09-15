package com.yatharth.contentplatform.content.idea.generation;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.entity.ContentCandidate;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Primary;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;

@Component
@Primary
@RequiredArgsConstructor
public class AIIdeaGenerationEngine implements IdeaGenerationEngine {

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    @Override
    public IdeaGenerationResult generate(
            ContentCandidate candidate,
            String niche
    ) {

        String systemPrompt = """
                You are a content strategy engine for a YouTube Shorts
                content platform.

                Your job is to transform existing content opportunities
                into original content concepts.

                Do NOT copy the source content.
                Do NOT reproduce the source creator's wording.
                Do NOT simply summarize the source.

                Instead, identify original angles, commentary,
                explanations, implications, comparisons, or developer
                perspectives that can be built from the underlying topic.

                Generate exactly 3 distinct content ideas.

                Each idea must contain:
                - title
                - hook
                - angle
                - description
                - originalityScore from 0 to 100
                - audienceFitScore from 0 to 100
                - transformationScore from 0 to 100

                The ideas should be suitable for short-form YouTube content.
                """;

        String userPrompt = """
                Generate content ideas for the following opportunity.

                Niche:
                %s

                Source title:
                %s

                Source description:
                %s

                Source URL:
                %s

                View count:
                %s

                Like count:
                %s

                Comment count:
                %s

                Opportunity score:
                %s

                Virality score:
                %s

                Audience fit score:
                %s

                Freshness score:
                %s

                Topic relevance score:
                %s

                Transformation potential score:
                %s

                Novelty score:
                %s

                Risk penalty:
                %s

                Create three genuinely different original angles.
                """.formatted(
                niche,
                safe(candidate.getSourceContent().getTitle()),
                safe(candidate.getSourceContent().getDescription()),
                safe(candidate.getSourceContent().getUrl()),
                candidate.getSourceContent().getViewCount(),
                candidate.getSourceContent().getLikeCount(),
                candidate.getSourceContent().getCommentCount(),
                candidate.getOpportunityScore(),
                candidate.getViralityScore(),
                candidate.getAudienceFitScore(),
                candidate.getFreshnessScore(),
                candidate.getTopicRelevanceScore(),
                candidate.getTransformationPotentialScore(),
                candidate.getNoveltyScore(),
                candidate.getRiskPenalty()
        );

        AiGenerationRequest request = new AiGenerationRequest(
                systemPrompt,
                userPrompt,
                buildResponseSchema()
        );

        String response = aiClient.generate(request);

        try {

            List<AIIdea> ideas = objectMapper.readValue(
                    response,
                    new TypeReference<List<AIIdea>>() {}
            );

            return new IdeaGenerationResult(
                    ideas.stream()
                            .map(idea -> new GeneratedIdea(
                                    idea.title(),
                                    idea.hook(),
                                    idea.angle(),
                                    idea.description(),
                                    idea.originalityScore(),
                                    idea.audienceFitScore(),
                                    idea.transformationScore()
                            ))
                            .toList()
            );

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "Failed to parse AI-generated ideas",
                    exception
            );
        }
    }

    private Map<String, Object> buildResponseSchema() {

        Map<String, Object> ideaSchema = Map.of(
                "type", "object",
                "properties", Map.of(
                        "title", Map.of("type", "string"),
                        "hook", Map.of("type", "string"),
                        "angle", Map.of("type", "string"),
                        "description", Map.of("type", "string"),
                        "originalityScore", Map.of("type", "number"),
                        "audienceFitScore", Map.of("type", "number"),
                        "transformationScore", Map.of("type", "number")
                ),
                "required", List.of(
                        "title",
                        "hook",
                        "angle",
                        "description",
                        "originalityScore",
                        "audienceFitScore",
                        "transformationScore"
                )
        );

        return Map.of(
                "type", "array",
                "items", ideaSchema
        );
    }


    private String safe(String value) {
        return value == null ? "" : value;
    }

    public record AIIdea(
            String title,
            String hook,
            String angle,
            String description,
            Double originalityScore,
            Double audienceFitScore,
            Double transformationScore
    ) {
    }
}