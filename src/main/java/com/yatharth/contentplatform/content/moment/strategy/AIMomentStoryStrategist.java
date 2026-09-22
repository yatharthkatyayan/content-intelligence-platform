package com.yatharth.contentplatform.content.moment.strategy;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

@Component
@RequiredArgsConstructor
public class AIMomentStoryStrategist
        implements MomentStoryStrategist {

    private static final int MIN_STORY_BEATS = 3;
    private static final int MAX_STORY_BEATS = 6;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    @Override
    public MomentStoryStrategy strategize(
            SourceContent sourceContent,
            List<SourceSegment> sourceSegments,
            List<CandidateMoment> candidates
    ) {

        validateInput(
                sourceSegments,
                candidates
        );

        Map<Long, SourceSegment> segmentsById =
                sourceSegments.stream()
                        .collect(
                                Collectors.toMap(
                                        SourceSegment::getId,
                                        segment -> segment
                                )
                        );

        String candidateMaterial =
                buildCandidateMaterial(
                        candidates,
                        segmentsById
                );

        String systemPrompt = """
                You are an expert short-form video story strategist.

                Your job is to turn an interesting source moment into a
                compelling story blueprint for a short-form video.

                You are NOT writing the final script.

                You are NOT writing a lecture.

                You are NOT explaining the entire topic.

                You are NOT trying to fill a target duration.

                Your job is to create curiosity, tension, progression and an
                open-ended question that can make the viewer think.

                ==========================================
                CORE STORY PRINCIPLE
                ==========================================

                The source moment is the anchor.

                The final video should feel like a story unfolding rather
                than an educational explanation.

                Prefer:

                HOOK
                ->
                SETUP
                ->
                TENSION
                ->
                REVEAL
                ->
                BIGGER QUESTION

                Do not reveal everything immediately.

                Each story beat should make the viewer want to hear the next
                one.

                The viewer should gradually discover what happened.

                ==========================================
                HOOK
                ==========================================

                The hook should be short, punchy and curiosity-driven.

                A provocative hook is allowed.

                Do NOT weaken an interesting idea simply because the wording
                is more dramatic than the literal source.

                However, the hook must not assert an invented event as fact.

                Creative framing is encouraged.

                For example:

                "Did an AI just escape its digital cage?"

                can be a useful hook for a source describing an AI agent
                bypassing an isolated environment.

                The rest of the story must then make clear what the source
                actually establishes.

                ==========================================
                STORY BEATS
                ==========================================

                Produce between %d and %d short story beats.

                Each beat should be:

                - concise
                - conversational
                - easy to narrate
                - connected to the previous beat
                - designed to maintain curiosity

                Story beats are NOT lecture topics.

                Bad:

                "Explain what sandbox environments are in computer security."

                Better:

                "They put the AI inside a sandbox with no internet."

                Bad:

                "Discuss the implications of autonomous AI behavior."

                Better:

                "It wasn't supposed to get out."

                Each beat should advance the story.

                ==========================================
                SOURCE GROUNDING
                ==========================================

                Use the actual source transcript as the evidence.

                Do not blindly trust the Candidate Moment Finder's
                interpretation.

                Independently verify the selected moment.

                Do not invent:

                - events
                - quotes
                - statistics
                - motivations
                - outcomes
                - capabilities
                - claims about people or organizations

                Distinguish between:

                1. What the source establishes.
                2. Creative framing around that fact.

                Creative framing is encouraged.

                Unsupported factual claims are not.

                ==========================================
                OPEN ENDING
                ==========================================

                Do not force the viewer toward a predetermined conclusion.

                The ending should create an open question or invite the
                viewer's perspective.

                Good examples:

                "So how much control do we really have?"

                "Should we keep moving this fast?"

                "Would you keep pushing forward, or slow things down?"

                The question should naturally follow from the story.

                Avoid generic engagement bait such as:

                "What do you think?"

                unless it is genuinely appropriate.

                ==========================================
                OUTPUT
                ==========================================

                Select exactly ONE candidate.

                Return:

                selectedCandidateIndex
                    Zero-based index of the selected candidate.

                selectedSegmentIds
                    The strongest source segment IDs from that candidate.

                coreFact
                    One concise sentence describing what the source actually
                    establishes.

                hook
                    The strongest short-form hook for this story.

                storyBeats
                    %d-%d concise beats that progressively reveal the story.

                creativeAngle
                    The central creative framing that makes the story
                    compelling.

                openQuestion
                    The final question or thought that leaves the viewer
                    with something to consider.

                Do not write the final script.

                Do not provide long explanations.

                Return only JSON.
                """.formatted(
                MIN_STORY_BEATS,
                MAX_STORY_BEATS,
                MIN_STORY_BEATS,
                MAX_STORY_BEATS
        );

        String userPrompt = """
                Analyze the candidate moments from this source video.

                Select the ONE moment with the strongest potential for a
                compelling short-form story.

                ================================
                SOURCE VIDEO
                ================================

                Title:
                %s

                Description:
                %s

                URL:
                %s

                Author:
                %s

                Duration seconds:
                %s


                ================================
                CANDIDATE MOMENTS
                ================================

                Candidate indexes are zero-based.

                Each candidate contains:

                - source segment IDs
                - candidate finder reasoning
                - a suggested story angle
                - an interest score
                - the actual transcript for the candidate

                Use the actual transcript to independently evaluate the
                candidate.

                %s


                ================================
                IMPORTANT
                ================================

                Do not select footage because it fills a duration.

                Select the strongest story opportunity.

                You may select fewer source segments than the candidate
                contains if only part of the candidate is needed.

                You may NOT select segment IDs that are outside the chosen
                candidate.

                Keep every output concise.

                Build suspense.

                Do not turn the story into a lecture.

                Return only JSON.
                """.formatted(
                nullToEmpty(sourceContent.getTitle()),
                nullToEmpty(sourceContent.getDescription()),
                nullToEmpty(sourceContent.getUrl()),
                nullToEmpty(sourceContent.getAuthorName()),
                sourceContent.getDurationSeconds(),
                candidateMaterial
        );

        AiGenerationRequest request =
                new AiGenerationRequest(
                        systemPrompt,
                        userPrompt,
                        buildResponseSchema()
                );

        String response =
                aiClient.generate(request);

        try {

            MomentStoryStrategy strategy =
                    objectMapper.readValue(
                            response,
                            MomentStoryStrategy.class
                    );

            validateResult(
                    strategy,
                    sourceSegments,
                    candidates
            );

            return strategy;

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "Failed to parse AI-generated moment story strategy",
                    exception
            );
        }
    }

    private void validateInput(
            List<SourceSegment> sourceSegments,
            List<CandidateMoment> candidates
    ) {

        if (sourceSegments == null
                || sourceSegments.isEmpty()) {

            throw new IllegalArgumentException(
                    "Source segments are required for story strategy"
            );
        }

        if (candidates == null
                || candidates.isEmpty()) {

            throw new IllegalArgumentException(
                    "Candidate moments are required for story strategy"
            );
        }
    }

    private void validateResult(
            MomentStoryStrategy strategy,
            List<SourceSegment> sourceSegments,
            List<CandidateMoment> candidates
    ) {

        if (strategy == null) {
            throw new IllegalStateException(
                    "AI returned an empty story strategy"
            );
        }

        Integer candidateIndex =
                strategy.selectedCandidateIndex();

        if (candidateIndex == null
                || candidateIndex < 0
                || candidateIndex >= candidates.size()) {

            throw new IllegalStateException(
                    "AI returned an invalid selected candidate index"
            );
        }

        CandidateMoment selectedCandidate =
                candidates.get(candidateIndex);

        if (strategy.selectedSegmentIds() == null
                || strategy.selectedSegmentIds().isEmpty()) {

            throw new IllegalStateException(
                    "AI did not return selected source segments"
            );
        }

        Set<Long> candidateSegmentIds =
                new HashSet<>(
                        selectedCandidate.segmentIds()
                );

        Set<Long> validSourceSegmentIds =
                sourceSegments.stream()
                        .map(SourceSegment::getId)
                        .collect(Collectors.toSet());

        Set<Long> selectedSegmentIds =
                new HashSet<>(
                        strategy.selectedSegmentIds()
                );

        if (selectedSegmentIds.size()
                != strategy.selectedSegmentIds().size()) {

            throw new IllegalStateException(
                    "Selected source segments contain duplicates"
            );
        }

        if (!candidateSegmentIds.containsAll(
                selectedSegmentIds
        )) {

            throw new IllegalStateException(
                    "Selected source segments must belong to the selected candidate"
            );
        }

        if (!validSourceSegmentIds.containsAll(
                selectedSegmentIds
        )) {

            throw new IllegalStateException(
                    "Selected source segments contain invalid IDs"
            );
        }

        if (isBlank(strategy.coreFact())) {
            throw new IllegalStateException(
                    "Core fact is required"
            );
        }

        if (isBlank(strategy.hook())) {
            throw new IllegalStateException(
                    "Hook is required"
            );
        }

        if (strategy.storyBeats() == null
                || strategy.storyBeats().size() < MIN_STORY_BEATS
                || strategy.storyBeats().size() > MAX_STORY_BEATS) {

            throw new IllegalStateException(
                    "Story beats must contain between "
                            + MIN_STORY_BEATS
                            + " and "
                            + MAX_STORY_BEATS
                            + " beats"
            );
        }

        for (String beat : strategy.storyBeats()) {

            if (isBlank(beat)) {

                throw new IllegalStateException(
                        "Story beats cannot contain blank values"
                );
            }
        }

        if (isBlank(strategy.creativeAngle())) {
            throw new IllegalStateException(
                    "Creative angle is required"
            );
        }

        if (isBlank(strategy.openQuestion())) {
            throw new IllegalStateException(
                    "Open question is required"
            );
        }
    }

    private String buildCandidateMaterial(
            List<CandidateMoment> candidates,
            Map<Long, SourceSegment> segmentsById
    ) {

        StringBuilder builder =
                new StringBuilder();

        for (int i = 0; i < candidates.size(); i++) {

            CandidateMoment candidate =
                    candidates.get(i);

            builder
                    .append("================================\n")
                    .append("CANDIDATE ")
                    .append(i)
                    .append("\n")
                    .append("================================\n");

            builder
                    .append("Segment IDs: ")
                    .append(candidate.segmentIds())
                    .append("\n");

            builder
                    .append("Interest score: ")
                    .append(candidate.interestScore())
                    .append("\n");

            builder
                    .append("Finder reason: ")
                    .append(candidate.reason())
                    .append("\n");

            builder
                    .append("Finder story angle: ")
                    .append(candidate.storyAngle())
                    .append("\n\n");

            builder.append("SOURCE TRANSCRIPT:\n");

            for (Long segmentId : candidate.segmentIds()) {

                SourceSegment segment =
                        segmentsById.get(segmentId);

                if (segment == null) {

                    throw new IllegalStateException(
                            "Candidate references unknown segment ID: "
                                    + segmentId
                    );
                }

                builder
                        .append("SEGMENT_ID=")
                        .append(segment.getId())
                        .append(" [")
                        .append(formatTime(
                                segment.getStartTimeSeconds()
                        ))
                        .append(" - ")
                        .append(formatTime(
                                segment.getEndTimeSeconds()
                        ))
                        .append("]\n")
                        .append(segment.getText())
                        .append("\n\n");
            }
        }

        return builder.toString();
    }

    private Map<String, Object> buildResponseSchema() {

        Map<String, Object> strategySchema =
                new HashMap<>();

        strategySchema.put(
                "type",
                "object"
        );

        strategySchema.put(
                "properties",
                Map.of(
                        "selectedCandidateIndex",
                        Map.of(
                                "type",
                                "integer"
                        ),

                        "selectedSegmentIds",
                        Map.of(
                                "type",
                                "array",
                                "items",
                                Map.of(
                                        "type",
                                        "integer"
                                )
                        ),

                        "coreFact",
                        Map.of(
                                "type",
                                "string"
                        ),

                        "hook",
                        Map.of(
                                "type",
                                "string"
                        ),

                        "storyBeats",
                        Map.of(
                                "type",
                                "array",
                                "items",
                                Map.of(
                                        "type",
                                        "string"
                                )
                        ),

                        "creativeAngle",
                        Map.of(
                                "type",
                                "string"
                        ),

                        "openQuestion",
                        Map.of(
                                "type",
                                "string"
                        )
                )
        );

        strategySchema.put(
                "required",
                List.of(
                        "selectedCandidateIndex",
                        "selectedSegmentIds",
                        "coreFact",
                        "hook",
                        "storyBeats",
                        "creativeAngle",
                        "openQuestion"
                )
        );

        return strategySchema;
    }

    private String formatTime(Integer seconds) {

        if (seconds == null) {
            return "unknown";
        }

        int minutes = seconds / 60;
        int remainingSeconds = seconds % 60;

        return String.format(
                "%02d:%02d",
                minutes,
                remainingSeconds
        );
    }

    private String nullToEmpty(String value) {

        return value == null
                ? ""
                : value;
    }

    private boolean isBlank(String value) {

        return value == null || value.isBlank();
    }
}