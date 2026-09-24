package com.yatharth.contentplatform.content.moment.strategy;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.anime.AnimeEpisodeContext;
import com.yatharth.contentplatform.source.anime.AnimeEpisodeContextProvider;
import com.yatharth.contentplatform.source.anime.AnimeEndingStyle;
import com.yatharth.contentplatform.source.anime.AnimeRetentionStyle;
import com.yatharth.contentplatform.source.anime.AnimeShortMode;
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
    private final AnimeEpisodeContextProvider animeEpisodeContextProvider;

    @Override
    public MomentStoryStrategy strategize(
            SourceContent sourceContent,
            List<SourceSegment> sourceSegments,
            List<CandidateMoment> candidates
    ) {

        return strategize(
                sourceContent,
                sourceSegments,
                candidates,
                null
        );
    }

    @Override
    public MomentStoryStrategy strategize(
            SourceContent sourceContent,
            List<SourceSegment> sourceSegments,
            List<CandidateMoment> candidates,
            String requestedContentMode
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

        AnimeEpisodeContext animeContext =
                animeEpisodeContextProvider.resolve(sourceContent);

        AnimeShortMode animeShortMode = resolveAnimeShortMode(
                animeContext,
                requestedContentMode
        );
        String episodeStoryContext = buildEpisodeStoryContext(
                animeContext,
                animeShortMode,
                sourceSegments
        );
        int minimumStoryBeats = animeShortMode == null
                ? MIN_STORY_BEATS
                : animeShortMode.minimumStoryBeats();
        int maximumStoryBeats = animeShortMode == null
                ? MAX_STORY_BEATS
                : animeShortMode.maximumStoryBeats();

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
                    Legacy compatibility field. For non-anime content this is
                    the final open question. For anime MOMENT_HOOK, set it to
                    the same text as engagementClose.

                retentionStyle
                    For anime only, the selected viewer-retention treatment.
                    Use one of the allowed anime styles supplied below.

                endingStyle
                    For anime only, the selected anime-native ending style.

                episodeSignificance
                    For anime only, one concise explanation of why this
                    moment matters in the wider episode, using the FULL
                    EPISODE CONTEXT when it adds useful meaning.

                engagementClose
                    For anime only, the final engaging line. It may be a
                    statement, theory tease, implication, prediction,
                    character take, cliffhanger, or question. Do NOT default
                    to generic "what do you think?" engagement bait.

                Do not write the final script.

                Do not provide long explanations.

                Return only JSON.
                """.formatted(
                minimumStoryBeats,
                maximumStoryBeats,
                minimumStoryBeats,
                maximumStoryBeats
        ) + animeContext.asPromptSection()
                + animeStoryStrategyInstructions(
                animeContext,
                animeShortMode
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
                candidateMaterial,
                episodeStoryContext
        );

        AiGenerationRequest request =
                new AiGenerationRequest(
                        systemPrompt,
                        userPrompt,
                        buildResponseSchema(animeShortMode == AnimeShortMode.MOMENT_HOOK)
                );

        String response =
                aiClient.generate(request);

        try {

            MomentStoryStrategy strategy =
                    objectMapper.readValue(
                            response,
                            MomentStoryStrategy.class
                    );

            strategy = normalizeAnimeMomentStrategy(
                    strategy,
                    candidates,
                    animeShortMode
            );

            validateResult(
                    strategy,
                    sourceSegments,
                    candidates,
                    animeShortMode,
                    minimumStoryBeats,
                    maximumStoryBeats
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
            List<CandidateMoment> candidates,
            AnimeShortMode requestedMode,
            int minimumStoryBeats,
            int maximumStoryBeats
    ) {

        if (strategy == null) {
            throw new IllegalStateException(
                    "AI returned an empty story strategy"
            );
        }

        if (requestedMode != null
                && !requestedMode.name().equals(strategy.contentMode())) {
            throw new IllegalStateException(
                    "AI returned a content mode different from the requested anime mode"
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
                || strategy.storyBeats().size() < minimumStoryBeats
                || strategy.storyBeats().size() > maximumStoryBeats) {

            throw new IllegalStateException(
                    "Story beats must contain between "
                            + minimumStoryBeats
                            + " and "
                            + maximumStoryBeats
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

        if (requestedMode == null && isBlank(strategy.openQuestion())) {
            throw new IllegalStateException(
                    "Open question is required"
            );
        }

        if (requestedMode == AnimeShortMode.MOMENT_HOOK) {
            validateAnimeMomentFields(strategy);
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

    private Map<String, Object> buildResponseSchema(boolean animeMode) {

        Map<String, Object> strategySchema = new HashMap<>();
        Map<String, Object> properties = new HashMap<>();

        properties.put("contentMode", Map.of("type", "string"));
        properties.put("selectedCandidateIndex", Map.of("type", "integer"));
        properties.put(
                "selectedSegmentIds",
                Map.of(
                        "type", "array",
                        "items", Map.of("type", "integer")
                )
        );
        properties.put("coreFact", Map.of("type", "string"));
        properties.put("hook", Map.of("type", "string"));
        properties.put(
                "storyBeats",
                Map.of(
                        "type", "array",
                        "items", Map.of("type", "string")
                )
        );
        properties.put("creativeAngle", Map.of("type", "string"));
        properties.put("openQuestion", Map.of("type", "string"));
        properties.put(
                "retentionStyle",
                Map.of(
                        "type", "string",
                        "enum", java.util.Arrays.stream(AnimeRetentionStyle.values())
                                .map(Enum::name)
                                .toList()
                )
        );
        properties.put(
                "endingStyle",
                Map.of(
                        "type", "string",
                        "enum", java.util.Arrays.stream(AnimeEndingStyle.values())
                                .map(Enum::name)
                                .toList()
                )
        );
        properties.put("episodeSignificance", Map.of("type", "string"));
        properties.put("engagementClose", Map.of("type", "string"));

        strategySchema.put("type", "object");
        strategySchema.put("properties", properties);
        List<String> required = new java.util.ArrayList<>(List.of(
                "selectedCandidateIndex",
                "selectedSegmentIds",
                "coreFact",
                "hook",
                "storyBeats",
                "creativeAngle",
                "openQuestion"
        ));

        if (animeMode) {
            required.add("contentMode");
            required.add("retentionStyle");
            required.add("endingStyle");
            required.add("episodeSignificance");
            required.add("engagementClose");
        }

        strategySchema.put("required", required);

        return strategySchema;
    }

    private String buildEpisodeStoryContext(
            AnimeEpisodeContext context,
            AnimeShortMode mode,
            List<SourceSegment> sourceSegments
    ) {
        if (!context.animeSource() || mode != AnimeShortMode.MOMENT_HOOK) {
            return "";
        }

        StringBuilder builder = new StringBuilder();
        builder.append("================================\n");
        builder.append("FULL EPISODE CONTEXT\n");
        builder.append("================================\n");
        builder.append("Use this transcript to understand characters, setup, ")
                .append("consequences, callbacks, and theory opportunities.\n");
        builder.append("It is CONTEXT, not permission to select footage outside ")
                .append("the chosen candidate.\n\n");

        for (SourceSegment segment : sourceSegments) {
            builder.append("SEGMENT_ID=")
                    .append(segment.getId())
                    .append(" [")
                    .append(formatTime(segment.getStartTimeSeconds()))
                    .append(" - ")
                    .append(formatTime(segment.getEndTimeSeconds()))
                    .append("] ")
                    .append(nullToEmpty(segment.getText()))
                    .append("\n");
        }

        return builder.toString();
    }

    private MomentStoryStrategy normalizeAnimeMomentStrategy(
            MomentStoryStrategy strategy,
            List<CandidateMoment> candidates,
            AnimeShortMode mode
    ) {
        if (strategy == null || mode != AnimeShortMode.MOMENT_HOOK) {
            return strategy;
        }

        int selectedCandidateIndex = resolveSelectedCandidateIndex(
                strategy,
                candidates
        );
        if (selectedCandidateIndex < 0) {
            return strategy;
        }

        CandidateMoment selectedCandidate = candidates.get(selectedCandidateIndex);

        return new MomentStoryStrategy(
                strategy.contentMode(),
                selectedCandidateIndex,
                List.copyOf(selectedCandidate.segmentIds()),
                strategy.coreFact(),
                strategy.hook(),
                strategy.storyBeats(),
                strategy.creativeAngle(),
                firstNonBlank(strategy.openQuestion(), strategy.engagementClose()),
                strategy.retentionStyle(),
                strategy.endingStyle(),
                strategy.episodeSignificance(),
                firstNonBlank(strategy.engagementClose(), strategy.openQuestion())
        );
    }

    private int resolveSelectedCandidateIndex(
            MomentStoryStrategy strategy,
            List<CandidateMoment> candidates
    ) {
        if (candidates == null || candidates.isEmpty()) {
            return -1;
        }

        List<Long> requestedSegmentIds = strategy.selectedSegmentIds();
        if (requestedSegmentIds != null && !requestedSegmentIds.isEmpty()) {
            int bestIndex = -1;
            long bestOverlap = 0;

            for (int index = 0; index < candidates.size(); index++) {
                CandidateMoment candidate = candidates.get(index);
                if (candidate.segmentIds() == null) {
                    continue;
                }

                long overlap = requestedSegmentIds.stream()
                        .filter(candidate.segmentIds()::contains)
                        .count();

                if (overlap > bestOverlap) {
                    bestOverlap = overlap;
                    bestIndex = index;
                }
            }

            if (bestIndex >= 0) {
                return bestIndex;
            }
        }

        Integer suppliedIndex = strategy.selectedCandidateIndex();
        if (suppliedIndex == null
                || suppliedIndex < 0
                || suppliedIndex >= candidates.size()) {
            return -1;
        }

        return suppliedIndex;
    }

    private void validateAnimeMomentFields(MomentStoryStrategy strategy) {
        if (isBlank(strategy.retentionStyle())) {
            throw new IllegalStateException("Anime retentionStyle is required");
        }
        try {
            AnimeRetentionStyle.valueOf(strategy.retentionStyle());
        } catch (IllegalArgumentException exception) {
            throw new IllegalStateException(
                    "Unsupported anime retentionStyle: " + strategy.retentionStyle(),
                    exception
            );
        }

        if (isBlank(strategy.endingStyle())) {
            throw new IllegalStateException("Anime endingStyle is required");
        }
        try {
            AnimeEndingStyle.valueOf(strategy.endingStyle());
        } catch (IllegalArgumentException exception) {
            throw new IllegalStateException(
                    "Unsupported anime endingStyle: " + strategy.endingStyle(),
                    exception
            );
        }

        if (isBlank(strategy.episodeSignificance())) {
            throw new IllegalStateException("Anime episodeSignificance is required");
        }
        if (isBlank(strategy.engagementClose())) {
            throw new IllegalStateException("Anime engagementClose is required");
        }
    }

    private String firstNonBlank(String first, String second) {
        return isBlank(first) ? second : first;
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

    private String animeStoryStrategyInstructions(
            AnimeEpisodeContext context,
            AnimeShortMode mode
    ) {
        if (!context.animeSource()) {
            return "";
        }

        if (mode != AnimeShortMode.MOMENT_HOOK) {
            return """

                ANIME RETENTION REQUIREMENTS

                This is an anime-episode Short. The story must preserve the
                entertainment value of the episode rather than translating it
                into a generic explainer.

                Build around a concrete character objective, pressure, turn,
                and consequence. The hook must create an OPEN LOOP around the
                episode's most compelling contradiction or danger without
                immediately giving away the payoff.

                Story beats must describe what CHANGES on screen, not abstract
                topics to explain. Favor beats that can be represented by a
                distinct source moment: confrontation, reaction, reveal,
                movement, decision, reversal, or consequence.

                Keep lore to the minimum required to understand the scene.
                Original narration should add context, interpretation, or the
                consequence the viewer might miss; it should not drain the
                scene of its tension by retelling every dubbed line.
                """ + animeModeInstructions(mode);
        }

        return """

                ANIME MOMENT_HOOK RETENTION REQUIREMENTS

                This is an anime-episode Moment Hook. Do NOT use the engagement
                grammar of a generic educational/explainer Short.

                Your primary objective is viewer retention while preserving
                the fun of watching anime: anticipation, rivalry, danger,
                surprise, character attitude, emotion, comedy timing, power
                reveals, consequences, mysteries, and theories.

                The FULL EPISODE CONTEXT is supplied so you understand why
                the candidate matters. Use it to interpret the moment and to
                choose a stronger framing. The actual playable source window
                remains the selected candidate; do not invent source footage.

                Choose exactly ONE retentionStyle:

                - HYPE: amplify anticipation around a reveal/action/payoff.
                - MYSTERY: withhold the explanation and make the viewer solve
                  what is happening.
                - THEORY: frame a plausible fictional interpretation or
                  possibility. Clearly phrase speculation as a theory,
                  possibility, or "what if" rather than established canon.
                - POWER_SCALE: frame the moment around what it demonstrates
                  or implies about strength, ability, limits, or matchup.
                - CHARACTER: frame the moment around personality, intent,
                  relationship, contradiction, or character growth.
                - EMOTIONAL: foreground grief, loyalty, fear, resolve,
                  sacrifice, relief, or another emotional change.
                - COMEDY: preserve setup and timing around the joke/reaction.
                - REVEAL: build toward a concrete reveal while withholding it
                  from the hook.
                - FORESHADOW: connect the moment to something later in this
                  episode without giving away the payoff too early.

                The SAME source scene can support different retention styles.
                Pick the style that makes THIS candidate most watchable.

                The hook must open a specific loop around a character,
                threat, contradiction, choice, mystery, or expected payoff.
                Avoid generic trailer language.

                Story beats must describe what changes in the story. They
                should move through a mini-arc such as:

                CONTEXT -> PRESSURE -> TURN -> PAYOFF -> IMPLICATION.

                Do NOT convert an exciting fight/reveal into trivia. If the
                candidate reason includes a physical reaction, attack,
                consequence, damage, reveal, or emotional payoff, that payoff
                must survive into the strategy.

                Anime may use fictional theories and interpretations as
                retention devices. They do not have to be proven canon, but
                they must be recognizable as speculation when speculative.
                Do not invent episode events or fake quotes.

                Choose exactly ONE endingStyle:

                - THEORY_TEASE
                - POWER_IMPLICATION
                - CHARACTER_TAKE
                - CLIFFHANGER
                - HIDDEN_DETAIL
                - PREDICTION
                - PAYOFF_LINE

                engagementClose must follow the chosen endingStyle. It should
                feel like an anime-native final beat, not a generic creator
                CTA. It does NOT need to be a question.

                Set legacy openQuestion to the same text as engagementClose
                for compatibility with the current pipeline.

                Original narration should add context, interpretation,
                anticipation, or implication. Never spend narration simply
                restating a dubbed line the viewer can hear.
                """ + animeModeInstructions(mode);
    }

    private AnimeShortMode resolveAnimeShortMode(
            AnimeEpisodeContext context,
            String requestedContentMode
    ) {
        if (!context.animeSource() || requestedContentMode == null) {
            return null;
        }

        try {
            return AnimeShortMode.valueOf(requestedContentMode);
        } catch (IllegalArgumentException exception) {
            throw new IllegalArgumentException(
                    "Unsupported anime short mode: " + requestedContentMode,
                    exception
            );
        }
    }

    private String animeModeInstructions(AnimeShortMode mode) {
        if (mode == null) {
            return "";
        }

        return mode == AnimeShortMode.EPISODE_RECAP
                ? """

                REQUESTED MODE: EPISODE_RECAP
                Set contentMode to EPISODE_RECAP. Treat the episode as a
                compressed entertainment story, not a factual summary. Select
                the minimum chronological source beats needed for a clear
                setup -> complication -> escalation -> turn/reveal -> payoff
                arc. The opening hook should frame the episode's central
                problem or reversal, then let the viewer progressively learn
                how the episode gets there. Preserve character reactions and
                the strongest dubbed moments as payoffs.
                """
                : """

                REQUESTED MODE: MOMENT_HOOK
                Set contentMode to MOMENT_HOOK. Select one decisive candidate
                and treat it as a complete mini-story, not a fact to explain.
                The hook should tease the contradiction, danger, reveal,
                emotional turn, theory, or power implication without spoiling
                the decisive dubbed line/action. Preserve the payoff described
                by the candidate and use the full-episode context to explain
                why the moment matters.
                """;
    }
}
