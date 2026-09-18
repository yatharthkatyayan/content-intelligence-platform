package com.yatharth.contentplatform.content.idea.generation;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.context.annotation.Primary;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;

@Component
@Primary
@RequiredArgsConstructor
@Slf4j
public class AIIdeaGenerationEngine implements IdeaGenerationEngine {

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    @Override
    public IdeaGenerationResult generate(
            ContentCandidate candidate,
            List<SourceSegment> sourceSegments,
            String niche
    ) {

        SourceContent sourceContent =
                candidate.getSourceContent();


        log.info("=================================================");
        log.info("[AI IDEA] GENERATION INPUT");
        log.info("=================================================");

        log.info("[AI IDEA] Candidate ID = {}", candidate.getId());
        log.info("[AI IDEA] Source Content ID = {}", sourceContent.getId());
        log.info("[AI IDEA] Niche = {}", niche);

        log.info("[AI IDEA] Source Title = {}",
                sourceContent.getTitle());

        log.info("[AI IDEA] Source Description = {}",
                sourceContent.getDescription());

        log.info("[AI IDEA] Source URL = {}",
                sourceContent.getUrl());

        log.info("[AI IDEA] Author = {}",
                sourceContent.getAuthorName());

        log.info("[AI IDEA] Published At = {}",
                sourceContent.getPublishedAt());

        log.info("[AI IDEA] Duration Seconds = {}",
                sourceContent.getDurationSeconds());

        log.info("[AI IDEA] View Count = {}",
                sourceContent.getViewCount());

        log.info("[AI IDEA] Like Count = {}",
                sourceContent.getLikeCount());

        log.info("[AI IDEA] Comment Count = {}",
                sourceContent.getCommentCount());

        log.info("[AI IDEA] Transcript Segment Count = {}",
                sourceSegments.size());

        log.info("[AI IDEA] ---------------- TRANSCRIPT ----------------");

        for (SourceSegment segment : sourceSegments) {

            log.info(
                    "[AI IDEA] Segment ID={} | Index={} | {}s -> {}s | Text={}",
                    segment.getId(),
                    segment.getSegmentIndex(),
                    segment.getStartTimeSeconds(),
                    segment.getEndTimeSeconds(),
                    segment.getText()
            );
        }

        log.info("[AI IDEA] ---------------- CANDIDATE SCORES ----------------");

        log.info("[AI IDEA] Opportunity Score = {}",
                candidate.getOpportunityScore());

        log.info("[AI IDEA] Virality Score = {}",
                candidate.getViralityScore());

        log.info("[AI IDEA] Audience Fit Score = {}",
                candidate.getAudienceFitScore());

        log.info("[AI IDEA] Freshness Score = {}",
                candidate.getFreshnessScore());

        log.info("[AI IDEA] Topic Relevance Score = {}",
                candidate.getTopicRelevanceScore());

        log.info("[AI IDEA] Transformation Potential Score = {}",
                candidate.getTransformationPotentialScore());

        log.info("[AI IDEA] Novelty Score = {}",
                candidate.getNoveltyScore());

        log.info("[AI IDEA] Risk Penalty = {}",
                candidate.getRiskPenalty());

        log.info("=================================================");


        String systemPrompt = """
                You are an expert content strategy engine for a
                YouTube Shorts transformation platform.

                Your job is to deeply understand an existing source video
                and create original short-form content ideas based on it.

                IMPORTANT:
                The source video is the factual and conceptual foundation
                for every idea.

                You are NOT creating ideas independently of the source.

                You must:
                - Understand what the source video actually discusses.
                - Identify its important claims, arguments, examples,
                  observations, or implications.
                - Find opportunities for meaningful transformation.
                - Create a genuinely different angle rather than summarizing
                  or copying the source.
                - Keep every idea grounded in information present in or
                  reasonably derived from the source.
                - Do not introduce an unrelated topic simply because it is
                  interesting.
                - Do not invent facts that are not supported by the source.
                - Do not copy the source creator's wording.
                - Do not simply summarize the source.

                A strong transformation may involve:
                - commentary
                - explanation
                - implications
                - comparisons
                - consequences
                - developer perspectives
                - practical interpretation
                - counterintuitive observations
                - connecting multiple ideas present in the source

                Generate exactly 3 distinct content ideas.

                Each idea must contain:
                - title
                - hook
                - angle
                - description
                - originalityScore from 0 to 100
                - audienceFitScore from 0 to 100
                - transformationScore from 0 to 100

                The three ideas must be meaningfully different from each
                other while remaining grounded in the same source video.

                Return only the requested JSON structure.
                """;

        String segmentContext =
                sourceSegments.stream()
                        .map(segment -> """
                                Segment ID: %d
                                Segment index: %d
                                Start: %d seconds
                                End: %d seconds
                                Text:
                                %s
                                """.formatted(
                                segment.getId(),
                                segment.getSegmentIndex(),
                                valueOrZero(
                                        segment.getStartTimeSeconds()
                                ),
                                valueOrZero(
                                        segment.getEndTimeSeconds()
                                ),
                                safe(segment.getText())
                        ))
                        .reduce("", (a, b) -> a + "\n" + b);

        String userPrompt = """
                Analyze the following source video and generate three
                original YouTube Shorts content ideas.

                ==============================
                CHANNEL CONTEXT
                ==============================

                Niche:
                %s

                ==============================
                SOURCE VIDEO
                ==============================

                Title:
                %s

                Description:
                %s

                URL:
                %s

                Author:
                %s

                Published at:
                %s

                Duration seconds:
                %s

                View count:
                %s

                Like count:
                %s

                Comment count:
                %s

                ==============================
                SOURCE TRANSCRIPT
                ==============================

                The following is the transcript of the source video,
                divided into timestamped segments.

                %s

                ==============================
                CANDIDATE ANALYSIS
                ==============================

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

                ==============================
                TASK
                ==============================

                First understand the source video as a whole.

                Then identify multiple possible ways to transform the
                source into original short-form content.

                Each proposed idea must be traceable back to the supplied
                source material.

                Do not create a generic idea about the broad topic.

                Create three genuinely different transformation angles.

                For each idea, explain the transformation through its
                angle and description rather than merely changing the
                wording of the source title.
                """.formatted(
                safe(niche),

                safe(sourceContent.getTitle()),
                safe(sourceContent.getDescription()),
                safe(sourceContent.getUrl()),
                safe(sourceContent.getAuthorName()),
                sourceContent.getPublishedAt(),
                valueOrZero(sourceContent.getDurationSeconds()),
                valueOrZero(sourceContent.getViewCount()),
                valueOrZero(sourceContent.getLikeCount()),
                valueOrZero(sourceContent.getCommentCount()),

                segmentContext,

                valueOrZero(candidate.getOpportunityScore()),
                valueOrZero(candidate.getViralityScore()),
                valueOrZero(candidate.getAudienceFitScore()),
                valueOrZero(candidate.getFreshnessScore()),
                valueOrZero(candidate.getTopicRelevanceScore()),
                valueOrZero(candidate.getTransformationPotentialScore()),
                valueOrZero(candidate.getNoveltyScore()),
                valueOrZero(candidate.getRiskPenalty())
        );


        log.info("=================================================");
        log.info("[AI IDEA] FINAL USER PROMPT");
        log.info("=================================================");
        log.info("[AI IDEA] {}", userPrompt);
        log.info("=================================================");

        AiGenerationRequest request =
                new AiGenerationRequest(
                        systemPrompt,
                        userPrompt,
                        buildResponseSchema()
                );

        String response =
                aiClient.generate(request);

        try {

            List<AIIdea> ideas =
                    objectMapper.readValue(
                            response,
                            new TypeReference<List<AIIdea>>() {}
                    );

            log.info("=================================================");
            log.info("[AI IDEA] GENERATED IDEAS");
            log.info("=================================================");

            for (int i = 0; i < ideas.size(); i++) {

                AIIdea idea = ideas.get(i);

                log.info(
                        "[AI IDEA] #{} | Title={} | Hook={} | Angle={} | "
                                + "Originality={} | AudienceFit={} | Transformation={}",
                        i + 1,
                        idea.title(),
                        idea.hook(),
                        idea.angle(),
                        idea.originalityScore(),
                        idea.audienceFitScore(),
                        idea.transformationScore()
                );

                log.info(
                        "[AI IDEA] #{} Description={}",
                        i + 1,
                        idea.description()
                );
            }

            log.info("=================================================");

            if (ideas.isEmpty()) {
                throw new IllegalStateException(
                        "AI generated no content ideas"
                );
            }

            return new IdeaGenerationResult(
                    ideas.stream()
                            .map(idea ->
                                    new GeneratedIdea(
                                            idea.title(),
                                            idea.hook(),
                                            idea.angle(),
                                            idea.description(),
                                            idea.originalityScore(),
                                            idea.audienceFitScore(),
                                            idea.transformationScore()
                                    )
                            )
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

        Map<String, Object> ideaSchema =
                Map.of(
                        "type", "object",
                        "properties", Map.of(
                                "title",
                                Map.of("type", "string"),

                                "hook",
                                Map.of("type", "string"),

                                "angle",
                                Map.of("type", "string"),

                                "description",
                                Map.of("type", "string"),

                                "originalityScore",
                                Map.of(
                                        "type", "number",
                                        "minimum", 0,
                                        "maximum", 100
                                ),

                                "audienceFitScore",
                                Map.of(
                                        "type", "number",
                                        "minimum", 0,
                                        "maximum", 100
                                ),

                                "transformationScore",
                                Map.of(
                                        "type", "number",
                                        "minimum", 0,
                                        "maximum", 100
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

    private int valueOrZero(Integer value) {
        return value == null ? 0 : value;
    }

    private long valueOrZero(Long value) {
        return value == null ? 0L : value;
    }

    private double valueOrZero(Double value) {
        return value == null ? 0.0 : value;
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