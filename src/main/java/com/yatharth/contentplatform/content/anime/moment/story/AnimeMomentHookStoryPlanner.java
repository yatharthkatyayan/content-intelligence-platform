package com.yatharth.contentplatform.content.anime.moment.story;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

@Component
@RequiredArgsConstructor
public class AnimeMomentHookStoryPlanner {

    private static final Set<String> ALLOWED_ROLES = Set.of(
            "SETUP",
            "REVEAL",
            "ACTION",
            "REACTION",
            "REVERSAL",
            "EXPLANATION",
            "PAYOFF",
            "AFTERMATH",
            "CONNECTIVE"
    );

    /**
     * The AI chooses only the important source anchors. Java inserts the
     * uncovered ranges as COMPRESSIBLE_GAP beats afterwards.
     */
    private static final int MAX_AI_ANCHORS = 12;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    public AnimeMomentHookStoryPlan plan(
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            CandidateMoment selectedCandidate,
            MomentStoryStrategy strategy
    ) {
        validateInput(
                sourceContent,
                episodeSegments,
                selectedCandidate,
                strategy
        );

        String basePrompt = userPrompt(
                sourceContent,
                episodeSegments,
                selectedCandidate,
                strategy
        );

        Exception lastFailure = null;

        for (int attempt = 1; attempt <= 3; attempt++) {
            String correction = lastFailure == null
                    ? ""
                    : """

                    ============================================================
                    PREVIOUS STORY PLAN HAD A VALIDATION ERROR
                    ============================================================
                    %s

                    Regenerate the story-compression plan while preserving the same
                    selected candidate and central story. Return only meaningful
                    SOURCE_ANCHOR ranges. Do not manufacture COMPRESSIBLE_GAP beats;
                    application code derives them automatically.
                    """.formatted(lastFailure.getMessage());

            String response = aiClient.generate(
                    new AiGenerationRequest(
                            systemPrompt(),
                            basePrompt + correction,
                            responseSchema(episodeSegments)
                    )
            );

            try {
                AnimeMomentHookStoryPlan aiPlan = objectMapper.readValue(
                        response,
                        AnimeMomentHookStoryPlan.class
                );

                validateAiPlan(
                        aiPlan,
                        episodeSegments,
                        selectedCandidate
                );

                AnimeMomentHookStoryPlan normalized = deriveCompressibleGaps(
                        aiPlan,
                        episodeSegments
                );

                validateNormalizedPlan(
                        normalized,
                        episodeSegments,
                        selectedCandidate
                );

                return normalized;
            } catch (Exception exception) {
                lastFailure = exception;
            }
        }

        throw new IllegalStateException(
                "AI could not produce a valid anime story-compression plan",
                lastFailure
        );
    }

    AnimeMomentHookStoryPlan deriveCompressibleGaps(
            AnimeMomentHookStoryPlan aiPlan,
            List<SourceSegment> episodeSegments
    ) {
        List<SourceSegment> ordered = orderedSegments(episodeSegments);
        Map<Long, Integer> positionById = new HashMap<>();
        for (int index = 0; index < ordered.size(); index++) {
            SourceSegment segment = ordered.get(index);
            if (segment.getId() != null) {
                positionById.put(segment.getId(), index);
            }
        }

        Integer rangeStart = positionById.get(aiPlan.narrativeStartSegmentId());
        Integer rangeEnd = positionById.get(aiPlan.narrativeEndSegmentId());
        if (rangeStart == null || rangeEnd == null) {
            throw new IllegalStateException(
                    "Anime story-compression range references unknown segment IDs"
            );
        }

        List<AnimeMomentHookStoryBeat> anchors = aiPlan.beats().stream()
                .sorted(Comparator.comparingInt(beat -> positionById.get(beat.startSegmentId())))
                .toList();

        List<AnimeMomentHookStoryBeat> timeline = new ArrayList<>();
        int cursor = rangeStart;
        int order = 0;

        for (AnimeMomentHookStoryBeat anchor : anchors) {
            int anchorStart = positionById.get(anchor.startSegmentId());
            int anchorEnd = positionById.get(anchor.endSegmentId());

            if (cursor < anchorStart) {
                timeline.add(new AnimeMomentHookStoryBeat(
                        order++,
                        "COMPRESSIBLE_GAP",
                        "CONNECTIVE",
                        ordered.get(cursor).getId(),
                        ordered.get(anchorStart - 1).getId(),
                        "Connective chronology between preserved source anchors.",
                        "Compress or bridge this range with concise narration over moving source footage when useful."
                ));
            }

            timeline.add(new AnimeMomentHookStoryBeat(
                    order++,
                    "SOURCE_ANCHOR",
                    normalizeRole(anchor.role()),
                    anchor.startSegmentId(),
                    anchor.endSegmentId(),
                    anchor.summary(),
                    anchor.editorialIntent()
            ));

            cursor = anchorEnd + 1;
        }

        if (cursor <= rangeEnd) {
            timeline.add(new AnimeMomentHookStoryBeat(
                    order,
                    "COMPRESSIBLE_GAP",
                    "CONNECTIVE",
                    ordered.get(cursor).getId(),
                    ordered.get(rangeEnd).getId(),
                    "Connective chronology after the final preserved source anchor.",
                    "Compress or bridge this range only if needed to complete the mini-story within the final runtime ceiling."
            ));
        }

        return new AnimeMomentHookStoryPlan(
                aiPlan.narrativeStartSegmentId(),
                aiPlan.narrativeEndSegmentId(),
                aiPlan.storyArc(),
                List.copyOf(timeline)
        );
    }

    void validateAiPlan(
            AnimeMomentHookStoryPlan plan,
            List<SourceSegment> episodeSegments,
            CandidateMoment selectedCandidate
    ) {
        validatePlanHeader(plan, episodeSegments, selectedCandidate);

        if (plan.beats() == null || plan.beats().isEmpty()) {
            throw new IllegalStateException(
                    "Anime story-compression plan requires SOURCE_ANCHOR beats"
            );
        }

        if (plan.beats().size() > MAX_AI_ANCHORS) {
            throw new IllegalStateException(
                    "Anime story-compression plan contains too many SOURCE_ANCHOR beats"
            );
        }

        Map<Long, SourceSegment> byId = byId(episodeSegments);
        SourceSegment rangeStartSegment = byId.get(plan.narrativeStartSegmentId());
        SourceSegment rangeEndSegment = byId.get(plan.narrativeEndSegmentId());
        int rangeStart = segmentIndex(rangeStartSegment);
        int rangeEnd = segmentIndex(rangeEndSegment);

        Set<Integer> orders = new HashSet<>();
        int previousOrder = -1;
        int previousEndIndex = rangeStart - 1;

        for (AnimeMomentHookStoryBeat beat : plan.beats()) {
            validateBeatCommon(beat, byId, rangeStart, rangeEnd);

            if (!"SOURCE_ANCHOR".equals(normalize(beat.type()))) {
                throw new IllegalStateException(
                        "AI story planner must return SOURCE_ANCHOR beats only; COMPRESSIBLE_GAP is derived by application code"
                );
            }

            if (!orders.add(beat.order())) {
                throw new IllegalStateException(
                        "Duplicate anime story-compression beat order: " + beat.order()
                );
            }
            if (beat.order() <= previousOrder) {
                throw new IllegalStateException(
                        "Anime SOURCE_ANCHOR order must be strictly ascending"
                );
            }
            previousOrder = beat.order();

            int beatStart = segmentIndex(byId.get(beat.startSegmentId()));
            int beatEnd = segmentIndex(byId.get(beat.endSegmentId()));
            if (beatStart <= previousEndIndex) {
                throw new IllegalStateException(
                        "Anime SOURCE_ANCHOR ranges cannot overlap or move backwards"
                );
            }
            previousEndIndex = beatEnd;
        }
    }

    void validateNormalizedPlan(
            AnimeMomentHookStoryPlan plan,
            List<SourceSegment> episodeSegments,
            CandidateMoment selectedCandidate
    ) {
        validatePlanHeader(plan, episodeSegments, selectedCandidate);

        if (plan.beats() == null || plan.beats().isEmpty()) {
            throw new IllegalStateException(
                    "Normalized anime story-compression plan requires beats"
            );
        }

        Map<Long, SourceSegment> byId = byId(episodeSegments);
        int rangeStart = segmentIndex(byId.get(plan.narrativeStartSegmentId()));
        int rangeEnd = segmentIndex(byId.get(plan.narrativeEndSegmentId()));

        int previousEndIndex = rangeStart - 1;
        int sourceAnchorCount = 0;

        for (AnimeMomentHookStoryBeat beat : plan.beats()) {
            validateBeatCommon(beat, byId, rangeStart, rangeEnd);

            String type = normalize(beat.type());
            if (!Set.of("SOURCE_ANCHOR", "COMPRESSIBLE_GAP").contains(type)) {
                throw new IllegalStateException(
                        "Unsupported anime story-compression beat type: " + beat.type()
                );
            }

            int beatStart = segmentIndex(byId.get(beat.startSegmentId()));
            int beatEnd = segmentIndex(byId.get(beat.endSegmentId()));
            if (beatStart != previousEndIndex + 1) {
                throw new IllegalStateException(
                        "Normalized anime story beats must partition the narrative range without gaps or overlap"
                );
            }
            previousEndIndex = beatEnd;

            if ("SOURCE_ANCHOR".equals(type)) {
                sourceAnchorCount++;
            }
        }

        if (previousEndIndex != rangeEnd) {
            throw new IllegalStateException(
                    "Normalized anime story beats must end at the narrative range boundary"
            );
        }
        if (sourceAnchorCount == 0) {
            throw new IllegalStateException(
                    "Normalized anime story plan requires at least one SOURCE_ANCHOR"
            );
        }
    }

    private void validatePlanHeader(
            AnimeMomentHookStoryPlan plan,
            List<SourceSegment> episodeSegments,
            CandidateMoment selectedCandidate
    ) {
        if (plan == null) {
            throw new IllegalStateException("Anime story-compression plan is required");
        }
        if (plan.narrativeStartSegmentId() == null
                || plan.narrativeEndSegmentId() == null) {
            throw new IllegalStateException(
                    "Anime story-compression range requires start and end segment IDs"
            );
        }

        Map<Long, SourceSegment> byId = byId(episodeSegments);
        SourceSegment start = byId.get(plan.narrativeStartSegmentId());
        SourceSegment end = byId.get(plan.narrativeEndSegmentId());
        if (start == null || end == null) {
            throw new IllegalStateException(
                    "Anime story-compression range references unknown segment IDs"
            );
        }
        if (segmentIndex(start) > segmentIndex(end)) {
            throw new IllegalStateException(
                    "Anime story-compression range must be chronological"
            );
        }

        int rangeStart = segmentIndex(start);
        int rangeEnd = segmentIndex(end);
        for (Long candidateId : selectedCandidate.segmentIds()) {
            SourceSegment candidateSegment = byId.get(candidateId);
            if (candidateSegment == null) {
                throw new IllegalStateException(
                        "Selected anime candidate references an unknown segment ID: " + candidateId
                );
            }
            int index = segmentIndex(candidateSegment);
            if (index < rangeStart || index > rangeEnd) {
                throw new IllegalStateException(
                        "Anime story-compression range must contain the selected candidate"
                );
            }
        }

        if (isBlank(plan.storyArc())) {
            throw new IllegalStateException(
                    "Anime story-compression plan requires a storyArc"
            );
        }
    }

    private void validateBeatCommon(
            AnimeMomentHookStoryBeat beat,
            Map<Long, SourceSegment> byId,
            int rangeStart,
            int rangeEnd
    ) {
        if (beat == null) {
            throw new IllegalStateException(
                    "Anime story-compression plan contains a null beat"
            );
        }
        if (beat.order() == null || beat.order() < 0) {
            throw new IllegalStateException(
                    "Anime story-compression beat order must be non-negative"
            );
        }
        if (!ALLOWED_ROLES.contains(normalizeRole(beat.role()))) {
            throw new IllegalStateException(
                    "Unsupported anime story-compression role: " + beat.role()
            );
        }
        SourceSegment beatStart = byId.get(beat.startSegmentId());
        SourceSegment beatEnd = byId.get(beat.endSegmentId());
        if (beatStart == null || beatEnd == null) {
            throw new IllegalStateException(
                    "Anime story-compression beat references unknown segment IDs"
            );
        }
        int startIndex = segmentIndex(beatStart);
        int endIndex = segmentIndex(beatEnd);
        if (startIndex > endIndex) {
            throw new IllegalStateException(
                    "Anime story-compression beat range must be chronological"
            );
        }
        if (startIndex < rangeStart || endIndex > rangeEnd) {
            throw new IllegalStateException(
                    "Anime story-compression beat must stay inside the narrative range"
            );
        }
        if (isBlank(beat.summary())) {
            throw new IllegalStateException(
                    "Anime story-compression beat summary is required"
            );
        }
        if (isBlank(beat.editorialIntent())) {
            throw new IllegalStateException(
                    "Anime story-compression beat editorialIntent is required"
            );
        }
    }

    private void validateInput(
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            CandidateMoment selectedCandidate,
            MomentStoryStrategy strategy
    ) {
        if (sourceContent == null) {
            throw new IllegalArgumentException("Source content is required");
        }
        if (episodeSegments == null || episodeSegments.isEmpty()) {
            throw new IllegalArgumentException("Anime episode transcript is required");
        }
        if (selectedCandidate == null
                || selectedCandidate.segmentIds() == null
                || selectedCandidate.segmentIds().isEmpty()) {
            throw new IllegalArgumentException("Selected anime candidate is required");
        }
        if (strategy == null) {
            throw new IllegalArgumentException("Anime story strategy is required");
        }
    }

    private String systemPrompt() {
        return """
                You are the story-compression planner for an anime MOMENT_HOOK.

                Your job is NOT to edit individual shots and NOT to write narration.

                Your job is to choose:
                1. one complete coherent chronological narrative range around the
                   selected candidate, and
                2. only the important SOURCE_ANCHOR ranges inside it.

                Application code will automatically classify every uncovered range
                between/around your SOURCE_ANCHORs as COMPRESSIBLE_GAP. Do NOT return
                COMPRESSIBLE_GAP beats yourself.

                ============================================================
                PRIMARY EDITORIAL PHILOSOPHY
                ============================================================

                Retention should come primarily from STORYTELLING.

                The original anime sequence is the narrative spine. Identify the
                high-value story regions containing the dialogue, acting, sound,
                reaction, action, reveal, emotion, reversal, explanation, comedy,
                suspense or payoff that makes this particular moment worth watching.

                A SOURCE_ANCHOR is an editorially important REGION, not a command to
                preserve every second of that region with original audio. It may be
                short or may cover a longer continuous exchange. The later Creative
                Director chooses the exact PLAY_SOURCE subranges whose original
                performance/audio materially improves the final edit.

                Everything you do not mark as a SOURCE_ANCHOR will be treated as
                compressible connective chronology later.

                ============================================================
                SOURCE_ANCHOR
                ============================================================

                Select SOURCE_ANCHOR for high-value story regions, including when
                appropriate:

                - an important line, decision or reveal,
                - a meaningful character reaction or relationship beat,
                - a confrontation, threat, joke, emotional turn or suspense beat,
                - an action, technique, transformation or visual escalation,
                - an impact, consequence or reversal,
                - an explanation whose performance changes the meaning of what the
                  viewer just saw,
                - the payoff/aftermath needed to complete the mini-story.

                These are examples, not a required beat checklist. Adapt to the actual
                episode and candidate. SOURCE_ANCHOR does NOT mean best quote only.
                Include enough adjacent source context for the region to make sense;
                the Creative Director will choose exact source-audio subranges later.

                ============================================================
                NARRATIVE RANGE AND 3-MINUTE OUTPUT CEILING
                ============================================================

                The selected candidate is the NUCLEUS, not the final boundary.

                Expand earlier or later when needed for setup, escalation, reactions,
                reversal, explanation and payoff. Several minutes of source may be
                compressed into the final Short.

                The COMPLETE RENDERED SHORT must never exceed 180 seconds, including:
                - source footage selected from important story regions,
                - generated narration over connective footage,
                - hook and ending narration.

                Therefore choose one coherent piece of story whose important regions
                can realistically fit inside that 180-second final edit. Do not expand
                the narrative so far that a coherent compression becomes impossible
                under three minutes.

                Do not expand merely to hit a duration target. Story completeness is
                more important than length, but 180 seconds is a hard ceiling.

                The chosen narrative range MUST contain every segment from the selected
                candidate.

                ============================================================
                STORY COMPLETENESS
                ============================================================

                Prefer a causal sequence such as:

                SETUP -> REVEAL -> REACTION -> ACTION -> REVERSAL -> EXPLANATION -> PAYOFF

                but adapt to the actual scene.

                Never stop at an apparent resolution if the immediate continuation
                changes its meaning. Include the relevant reaction, explanation,
                reversal or consequence when it is required to understand what changed.

                Do not invent events that are not supported by the episode transcript.

                Return JSON only.
                """;
    }

    private String userPrompt(
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            CandidateMoment selectedCandidate,
            MomentStoryStrategy strategy
    ) {
        return """
                Build the anime Moment Hook story-compression plan.

                TITLE:
                %s

                SELECTED CANDIDATE REASON:
                %s

                SELECTED CANDIDATE STORY ANGLE:
                %s

                SELECTED CANDIDATE SEGMENT IDS:
                %s

                APPROVED MOMENT STRATEGY:
                %s

                ============================================================
                FULL EPISODE TRANSCRIPT
                ============================================================

                %s

                ============================================================
                OUTPUT GOAL
                ============================================================

                1. Choose narrativeStartSegmentId and narrativeEndSegmentId for one
                   complete chronological mini-story around the selected candidate.

                2. Return ONLY the important SOURCE_ANCHOR ranges inside that narrative
                   range. Application code will derive every uncovered range as a
                   COMPRESSIBLE_GAP automatically.

                3. SOURCE_ANCHOR ranges must be chronological and must not overlap.
                   They do NOT need to touch. They may be short or long depending on
                   how much story context is useful for the later Creative Director.

                4. Give each SOURCE_ANCHOR one role:
                   SETUP, REVEAL, ACTION, REACTION, REVERSAL, EXPLANATION,
                   PAYOFF, AFTERMATH, or CONNECTIVE.

                5. Select anchors because they are high-value STORY REGIONS. Do not
                   mark ordinary connective material as an anchor simply because it
                   lies between important moments. The Creative Director decides which
                   exact parts deserve original source audio versus compression.

                6. Plan with the HARD FINAL OUTPUT CEILING of 180 seconds in mind.
                   The final video also needs room for hook, bridge narration and an
                   ending, so keep the narrative scope selective enough to fit under
                   three minutes without cutting off the payoff.

                Keep the selected candidate inside the chosen narrative range.
                Do not invent segment IDs.
                Every returned beat type must be SOURCE_ANCHOR.
                Return JSON only.
                """.formatted(
                value(sourceContent.getTitle()),
                value(selectedCandidate.reason()),
                value(selectedCandidate.storyAngle()),
                selectedCandidate.segmentIds(),
                strategySummary(strategy),
                transcript(episodeSegments)
        );
    }

    private String strategySummary(MomentStoryStrategy strategy) {
        return """
                coreFact: %s
                hook: %s
                storyBeats: %s
                creativeAngle: %s
                retentionStyle: %s
                endingStyle: %s
                episodeSignificance: %s
                engagementClose: %s
                """.formatted(
                value(strategy.coreFact()),
                value(strategy.hook()),
                strategy.storyBeats() == null ? List.of() : strategy.storyBeats(),
                value(strategy.creativeAngle()),
                value(strategy.retentionStyle()),
                value(strategy.endingStyle()),
                value(strategy.episodeSignificance()),
                value(strategy.engagementClose())
        );
    }

    private String transcript(List<SourceSegment> segments) {
        return segments.stream()
                .filter(segment -> segment != null
                        && segment.getId() != null
                        && segment.getStartTimeSeconds() != null
                        && segment.getEndTimeSeconds() != null)
                .sorted(Comparator.comparingInt(this::segmentIndex))
                .map(segment -> "[%d] %s-%s | %s".formatted(
                        segment.getId(),
                        format(segment.getStartTimeSeconds()),
                        format(segment.getEndTimeSeconds()),
                        value(segment.getText())
                ))
                .collect(Collectors.joining("\n"));
    }

    private Map<String, Object> responseSchema(List<SourceSegment> episodeSegments) {
        List<Long> validSegmentIds = episodeSegments.stream()
                .filter(segment -> segment != null && segment.getId() != null)
                .sorted(Comparator.comparingInt(this::segmentIndex))
                .map(SourceSegment::getId)
                .toList();

        Map<String, Object> segmentIdSchema = new LinkedHashMap<>();
        segmentIdSchema.put("type", "integer");
        segmentIdSchema.put("enum", validSegmentIds);
        Map<String, Object> beatProperties = new LinkedHashMap<>();
        beatProperties.put("order", Map.of("type", "integer"));
        beatProperties.put("type", Map.of(
                "type", "string",
                "enum", List.of("SOURCE_ANCHOR")
        ));
        beatProperties.put("role", Map.of(
                "type", "string",
                "enum", List.copyOf(ALLOWED_ROLES)
        ));
        beatProperties.put("startSegmentId", segmentIdSchema);
        beatProperties.put("endSegmentId", segmentIdSchema);
        beatProperties.put("summary", Map.of("type", "string"));
        beatProperties.put("editorialIntent", Map.of("type", "string"));

        Map<String, Object> beatSchema = new HashMap<>();
        beatSchema.put("type", "object");
        beatSchema.put("properties", beatProperties);
        beatSchema.put("required", List.of(
                "order",
                "type",
                "role",
                "startSegmentId",
                "endSegmentId",
                "summary",
                "editorialIntent"
        ));

        Map<String, Object> properties = new LinkedHashMap<>();
        properties.put("narrativeStartSegmentId", segmentIdSchema);
        properties.put("narrativeEndSegmentId", segmentIdSchema);
        properties.put("storyArc", Map.of("type", "string"));
        properties.put("beats", Map.of(
                "type", "array",
                "items", beatSchema
        ));

        Map<String, Object> schema = new LinkedHashMap<>();
        schema.put("type", "object");
        schema.put("properties", properties);
        schema.put("required", List.of(
                "narrativeStartSegmentId",
                "narrativeEndSegmentId",
                "storyArc",
                "beats"
        ));
        return schema;
    }

    private List<SourceSegment> orderedSegments(List<SourceSegment> episodeSegments) {
        return episodeSegments.stream()
                .filter(segment -> segment != null && segment.getId() != null)
                .sorted(Comparator.comparingInt(this::segmentIndex))
                .toList();
    }

    private Map<Long, SourceSegment> byId(List<SourceSegment> episodeSegments) {
        return episodeSegments.stream()
                .filter(segment -> segment != null && segment.getId() != null)
                .collect(Collectors.toMap(
                        SourceSegment::getId,
                        Function.identity()
                ));
    }

    private int segmentIndex(SourceSegment segment) {
        if (segment.getSegmentIndex() != null) {
            return segment.getSegmentIndex();
        }
        if (segment.getStartTimeSeconds() != null) {
            return (int) Math.round(segment.getStartTimeSeconds() * 1000.0);
        }
        throw new IllegalStateException(
                "Anime source segment requires a segment index or timestamp"
        );
    }

    private String normalize(String value) {
        return value(value).toUpperCase(Locale.ROOT);
    }

    private String normalizeRole(String value) {
        return normalize(value);
    }

    private boolean isBlank(String value) {
        return value == null || value.isBlank();
    }

    private String value(String value) {
        return value == null ? "" : value.trim();
    }

    private String format(double value) {
        return String.format(Locale.ROOT, "%.3f", value);
    }
}
