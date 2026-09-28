package com.yatharth.contentplatform.content.anime.moment.creative;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.ai.AiImageInput;
import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryBeat;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeFramingMode;
import com.yatharth.contentplatform.content.moment.creative.CreativeImageMotion;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.creative.CreativeVisual;
import com.yatharth.contentplatform.content.moment.creative.CreativeVisualType;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.source.anime.AnimeShortMode;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

@Component
@RequiredArgsConstructor
public class AnimeMomentHookCreativeDirector {

    private static final Set<String> ALLOWED_TYPES = Set.of(
            "PLAY_SOURCE",
            "NARRATION_OVER_SOURCE",
            "NARRATION",
            "END"
    );

    private static final Set<String> ALLOWED_FRAMINGS = Set.of(
            "FIT_BLUR",
            "PORTRAIT_CENTER",
            "COVER_CROP"
    );

    /**
     * Source anime always remains at natural speed.
     * Only generated narration is accelerated.
     */
    private static final double NARRATION_PLAYBACK_RATE = 1.0;

    /**
     * Conservative planning estimate for local/Kokoro narration before
     * playback acceleration. The media worker still measures real TTS duration.
     */
    private static final double NATURAL_NARRATION_WORDS_PER_SECOND = 2.5;

    /**
     * Small planning buffer for punctuation and TTS cadence.
     */
    private static final double NARRATION_FIT_SAFETY_SECONDS = 0.75;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;
    private final AnimeSourceWindowBuilder sourceWindowBuilder;

    public CreativePlan direct(
            SourceContent sourceContent,
            List<SourceSegment> selectedCandidateSegments,
            MomentStoryStrategy strategy,
            AnimeMomentHookScript script,
            AnimeMomentHookStoryPlan storyPlan
    ) {
        return direct(
                sourceContent,
                selectedCandidateSegments,
                strategy,
                script,
                storyPlan,
                List.of()
        );
    }

    public CreativePlan direct(
            SourceContent sourceContent,
            List<SourceSegment> selectedCandidateSegments,
            MomentStoryStrategy strategy,
            AnimeMomentHookScript script,
            List<AiImageInput> visualContextImages
    ) {
        return direct(
                sourceContent,
                selectedCandidateSegments,
                strategy,
                script,
                null,
                visualContextImages
        );
    }

    public CreativePlan direct(
            SourceContent sourceContent,
            List<SourceSegment> selectedCandidateSegments,
            MomentStoryStrategy strategy,
            AnimeMomentHookScript script,
            AnimeMomentHookStoryPlan storyPlan,
            List<AiImageInput> visualContextImages
    ) {
        if (sourceContent == null || strategy == null || script == null) {
            throw new IllegalArgumentException("Anime creative input is required");
        }

        List<AiImageInput> safeVisualContextImages =
                visualContextImages == null
                        ? List.of()
                        : List.copyOf(visualContextImages);

        List<AnimeSourceWindow> windows =
                sourceWindowBuilder.build(selectedCandidateSegments);

        String visualTimeline =
                analyzeVisualTimeline(
                        sourceContent,
                        strategy,
                        safeVisualContextImages
                );

        String basePrompt = userPrompt(
                sourceContent,
                strategy,
                script,
                storyPlan,
                selectedCandidateSegments,
                windows,
                visualTimeline
        );

        Exception lastFailure = null;

        /*
         * Retries are only for malformed/technically invalid plans.
         *
         * We intentionally do NOT reject a plan because of subjective editing
         * choices such as:
         * - static vs moving opening
         * - whether a specific line must use original audio
         * - whether narration may cover a dialogue window
         * - exact hook position
         *
         * Those are AI/editorial decisions and should be evaluated from the
         * rendered video, not hard-coded around one episode.
         */
        for (int attempt = 1; attempt <= 3; attempt++) {

            String correction = lastFailure == null
                    ? ""
                    : """

                    ============================================================
                    PREVIOUS PLAN HAD A TECHNICAL VALIDATION ERROR
                    ============================================================
                    %s

                    Regenerate the plan while fixing only this technical issue.
                    Do not change creative choices unless required to make the
                    plan renderable.

                    Application code owns NARRATION_OVER_SOURCE timing and source-window
                    bookkeeping. Do not spend retries trying to micro-fit narration into
                    exact timestamps. Focus on selecting coherent PLAY_SOURCE footage and
                    placing narration references in the right story order.
                    """.formatted(
                    lastFailure.getMessage()
            );

            String response = aiClient.generate(
                    new AiGenerationRequest(
                            systemPrompt(),
                            basePrompt + correction,
                            responseSchema(script)
                    )
            );

            try {
                AnimeMomentHookCreativePlan plan =
                        objectMapper.readValue(
                                response,
                                AnimeMomentHookCreativePlan.class
                        );

                AnimeMomentHookCreativePlan resolvedPlan =
                        resolveApplicationOwnedMovingMetadata(
                                plan,
                                windows,
                                script,
                                storyPlan,
                                selectedCandidateSegments
                        );

                return validateAndConvert(
                        resolvedPlan,
                        windows,
                        script,
                        storyPlan,
                        selectedCandidateSegments
                );

            } catch (Exception exception) {
                lastFailure = exception;
            }
        }

        throw new IllegalStateException(
                "AI could not produce a technically valid anime Moment Hook creative plan",
                lastFailure
        );
    }

    private String analyzeVisualTimeline(
            SourceContent sourceContent,
            MomentStoryStrategy strategy,
            List<AiImageInput> visualContextImages
    ) {
        if (visualContextImages == null
                || visualContextImages.isEmpty()) {
            return "(visual timeline unavailable)";
        }

        List<AiImageInput> indexedImages =
                new ArrayList<>();

        for (int index = 0;
             index < visualContextImages.size();
             index++) {

            AiImageInput image =
                    visualContextImages.get(index);

            indexedImages.add(
                    new AiImageInput(
                            "FRAME_INDEX="
                                    + index
                                    + " | "
                                    + value(image.label()),
                            image.mimeType(),
                            image.base64Data()
                    )
            );
        }

        String response;

        try {
            response =
                    aiClient.generate(
                            new AiGenerationRequest(
                                    visualAnalysisSystemPrompt(),
                                    visualAnalysisUserPrompt(
                                            sourceContent,
                                            strategy,
                                            indexedImages.size()
                                    ),
                                    visualAnalysisResponseSchema(),
                                    indexedImages
                            )
                    );
        } catch (RuntimeException exception) {
            return rawVisualTimeline(
                    indexedImages
            );
        }

        try {
            VisualContextAnalysis analysis =
                    objectMapper.readValue(
                            response,
                            VisualContextAnalysis.class
                    );

            return buildVisualTimeline(
                    indexedImages,
                    analysis
            );

        } catch (Exception exception) {
            return rawVisualTimeline(
                    indexedImages
            );
        }
    }

    private String visualAnalysisSystemPrompt() {
        return """
                You are analyzing representative frames from one continuous anime
                candidate moment for a video editor.

                Your task is observation and continuity mapping, NOT final editing.

                For every supplied frame:
                - describe only what is visibly happening,
                - identify visible characters by supplied story names only when the
                  identity is reasonably clear; otherwise use neutral descriptions
                  such as swordsman, giant opponent, ally, reaction shot, weapon,
                  battlefield, etc.,
                - identify the main visible action/reaction/change,
                - assign one broad editorialRole,
                - state briefly what continuity/story function the shot could serve.

                Allowed editorialRole values:
                SETUP
                ACTION
                REACTION
                IMPACT
                REVEAL
                AFTERMATH
                TRANSITION
                OTHER

                Do not decide whether a frame MUST be included.
                Do not invent motion that is not visible from the representative
                frame.
                Do not invent dialogue.
                Do not rewrite timestamps.
                Return one result for each supplied FRAME_INDEX.
                Return JSON only.
                """;
    }

    private String visualAnalysisUserPrompt(
            SourceContent sourceContent,
            MomentStoryStrategy strategy,
            int frameCount
    ) {
        return """
                Analyze %d chronological representative frames from this candidate.

                EPISODE / SOURCE TITLE:
                %s

                CORE FACT:
                %s

                STORY HOOK:
                %s

                STORY BEATS:
                %s

                CREATIVE ANGLE:
                %s

                The frames are already ordered chronologically and each image label
                contains FRAME_INDEX plus the authoritative sample/source-shot
                timestamp range.

                Produce one analysis item for every FRAME_INDEX from 0 through %d.

                Focus on concrete visual information the final Creative Director
                cannot learn from subtitles alone: who is on screen, apparent
                attack/reaction/impact/reveal state, composition changes, aftermath,
                and how the shot may connect the surrounding sequence.
                """.formatted(
                frameCount,
                value(sourceContent == null
                        ? null
                        : sourceContent.getTitle()),
                value(strategy == null
                        ? null
                        : strategy.coreFact()),
                value(strategy == null
                        ? null
                        : strategy.hook()),
                strategy == null
                        ? "(none)"
                        : buildStoryBeats(
                        strategy.storyBeats()
                ),
                value(strategy == null
                        ? null
                        : strategy.creativeAngle()),
                Math.max(
                        0,
                        frameCount - 1
                )
        );
    }

    private Map<String, Object> visualAnalysisResponseSchema() {

        Map<String, Object> frameProperties =
                new HashMap<>();

        frameProperties.put(
                "frameIndex",
                Map.of(
                        "type",
                        "integer"
                )
        );

        frameProperties.put(
                "visualDescription",
                Map.of(
                        "type",
                        "string"
                )
        );

        frameProperties.put(
                "editorialRole",
                Map.of(
                        "type",
                        "string",
                        "enum",
                        List.of(
                                "SETUP",
                                "ACTION",
                                "REACTION",
                                "IMPACT",
                                "REVEAL",
                                "AFTERMATH",
                                "TRANSITION",
                                "OTHER"
                        )
                )
        );

        frameProperties.put(
                "continuityValue",
                Map.of(
                        "type",
                        "string"
                )
        );

        Map<String, Object> frameSchema =
                Map.of(
                        "type",
                        "object",
                        "properties",
                        frameProperties,
                        "required",
                        List.of(
                                "frameIndex",
                                "visualDescription",
                                "editorialRole",
                                "continuityValue"
                        )
                );

        return Map.of(
                "type",
                "object",
                "properties",
                Map.of(
                        "frames",
                        Map.of(
                                "type",
                                "array",
                                "items",
                                frameSchema
                        )
                ),
                "required",
                List.of(
                        "frames"
                )
        );
    }

    private String buildVisualTimeline(
            List<AiImageInput> indexedImages,
            VisualContextAnalysis analysis
    ) {
        Map<Integer, VisualFrameAnalysis> byIndex =
                new HashMap<>();

        if (analysis != null
                && analysis.frames() != null) {

            for (VisualFrameAnalysis frame :
                    analysis.frames()) {

                if (frame == null
                        || frame.frameIndex() < 0
                        || frame.frameIndex() >= indexedImages.size()) {
                    continue;
                }

                byIndex.putIfAbsent(
                        frame.frameIndex(),
                        frame
                );
            }
        }

        StringBuilder timeline =
                new StringBuilder();

        for (int index = 0;
             index < indexedImages.size();
             index++) {

            AiImageInput image =
                    indexedImages.get(index);

            VisualFrameAnalysis frame =
                    byIndex.get(index);

            timeline.append("FRAME ")
                    .append(index)
                    .append(" | ")
                    .append(value(image.label()));

            if (frame != null) {
                timeline.append('\n')
                        .append("  role: ")
                        .append(value(frame.editorialRole()))
                        .append('\n')
                        .append("  visible: ")
                        .append(value(frame.visualDescription()))
                        .append('\n')
                        .append("  continuity: ")
                        .append(value(frame.continuityValue()));
            } else {
                timeline.append('\n')
                        .append("  role: OTHER")
                        .append('\n')
                        .append("  visible: description unavailable")
                        .append('\n')
                        .append("  continuity: use timestamp as available source context");
            }

            timeline.append('\n');
        }

        return timeline.toString().trim();
    }

    private String rawVisualTimeline(
            List<AiImageInput> indexedImages
    ) {
        StringBuilder timeline =
                new StringBuilder();

        for (int index = 0;
             index < indexedImages.size();
             index++) {

            timeline.append("FRAME ")
                    .append(index)
                    .append(" | ")
                    .append(value(
                            indexedImages.get(index)
                                    .label()
                    ))
                    .append('\n');
        }

        return timeline.toString().trim();
    }

    private String systemPrompt() {
        return """
                You are the creative director for an anime MOMENT_HOOK Short.

                Your job is editorial, not mechanical. Make a compelling short from
                the supplied story context, script, and episode windows.

                Build a concise mini-arc such as:
                hook / curiosity -> context or pressure -> strong moment ->
                consequence / reaction -> payoff or interpretation.

                This is guidance, not a rigid template. Use the structure that best
                fits the actual moment.

                ============================================================
                PRIMARY EDITING MODEL: STORY COMPRESSION
                ============================================================

                This Moment Hook should feel like a compressed piece of the original
                anime story or fight, not a montage of isolated highlight shots.

                The supplied STORY COMPRESSION PLAN identifies semantic beats:

                SOURCE_ANCHOR
                    A moment whose original anime dialogue/performance/audio MUST
                    be preserved with PLAY_SOURCE because hearing or
                    experiencing it carries the story: attack calls, reactions,
                    confrontations, impacts, reveals, reversals, explanations and
                    payoffs.

                COMPRESSIBLE_GAP
                    Connective chronology that can usually be shortened with
                    NARRATION_OVER_SOURCE while moving source footage continues.

                Treat the anime sequence as the narrative spine.

                Prefer a rhythm like:

                PLAY_SOURCE (meaningful source anchor)
                -> NARRATION_OVER_SOURCE (compress connective time)
                -> PLAY_SOURCE (next meaningful anchor)
                -> NARRATION_OVER_SOURCE
                -> PLAY_SOURCE (reversal/payoff)

                This is not a mandatory alternation pattern. Adjacent SOURCE_ANCHOR
                beats may become one longer coherent PLAY_SOURCE run when that makes
                the source performance stronger.

                Do not use narration over SOURCE_ANCHOR footage. SOURCE_ANCHOR is a protected original-audio range, not a suggestion.

                Do not split one coherent source-audio exchange into several micro
                clips solely to create visual cuts. Story clarity and performance
                continuity are more important than edit density.

                ============================================================
                SOURCE WINDOW MEANING
                ============================================================

                DIALOGUE_RUN:
                Episode footage with subtitle/dialogue context.

                VISUAL_GAP:
                Real episode footage where subtitles are absent. It can contain
                action, attacks, transformations, reactions, impact frames, reveals,
                pauses, music-only footage, or other useful visuals.

                Never assume VISUAL_GAP means unimportant footage.

                ============================================================
                VISUAL TIMELINE
                ============================================================

                You receive a chronological VISUAL TIMELINE built from representative
                frames sampled from the selected candidate.

                Each entry contains:
                - the exact sampled/source-shot timestamp range,
                - a visible-scene description,
                - an editorial role such as SETUP, ACTION, REACTION, IMPACT,
                  REVEAL, AFTERMATH, TRANSITION or OTHER,
                - and a short continuity note explaining how that shot may connect
                  the surrounding story.

                The timestamps are authoritative. The descriptions are observations
                from actual episode frames, not invented source footage.

                Use this timeline to understand what happens visually inside
                subtitle-free areas: attacks, movement, transformations, reactions,
                impact shots, character positioning, aftermath and scene changes.

                When the visual timeline contains a meaningful action, reaction,
                confrontation, reveal or consequence, strongly consider showing the
                corresponding source range instead of summarizing past it.

                The viewer should receive enough actual anime footage to understand
                the causal sequence of the moment. Do not reduce a visually rich
                candidate to only two or three isolated source clips simply because
                narration can summarize the rest.

                ============================================================
                ALLOWED SCENE TYPES
                ============================================================

                PLAY_SOURCE

                Moving anime at natural 1.0x with original source audio.
                Use when hearing the original performance/audio improves the edit.

                PLAY_SOURCE must use scriptTextRef NONE.

                ------------------------------------------------------------

                NARRATION_OVER_SOURCE

                Moving anime at natural 1.0x with source audio muted.
                Generated narration plays at 1.0x with synchronized
                generated captions.

                Use this only over COMPRESSIBLE_GAP footage. Never cover SOURCE_ANCHOR footage with generated narration.

                ------------------------------------------------------------

                NARRATION

                Generated narration over an intentional static source frame.
                This is allowed anywhere, including the opening, when a hold creates
                a stronger hook or clearer explanation.

                ------------------------------------------------------------

                END

                Final generated engagement close.

                ============================================================
                CREATIVE GUIDANCE
                ============================================================

                STORY COMPLETENESS MATTERS MORE THAN MAKING THE SHORTEST POSSIBLE
                EDIT.

                A story-rich Moment Hook can naturally use up to 180 seconds
                when compressing a multi-minute fight/story sequence, but this is
                creative guidance, NOT a minimum duration. Use only the time the
                selected sequence earns and never exceed the technical ceiling.

                Before returning the plan, mentally map the important supplied story
                beats onto the timeline. Do not skip a pivotal action, reaction,
                reveal, consequence or payoff when the audience needs it to
                understand why the moment matters.

                In particular, do not jump directly from:
                - setup to aftermath,
                - attack call to result,
                - power reveal to ending,
                - victory-looking moment to consequence

                when the selected source contains useful fight footage, reaction
                shots, impact, escalation or explanation between those beats.

                Reactions are part of the story. Preserve character reactions,
                opponent reactions, battlefield reactions and immediate consequences
                when they make the escalation clearer or more entertaining.

                Action is part of the story. If a release, attack, transformation or
                clash is central to the hook, strongly prefer showing enough of that
                action to make the payoff satisfying instead of summarizing it away.

                Moving anime should normally carry most of the timeline when useful
                moving footage exists.

                Prefer NARRATION_OVER_SOURCE over a static NARRATION hold whenever
                suitable non-anchor moving footage exists. That moving footage may
                contain source dialogue or other source audio; its audio will be muted
                under narration. Preserve original audio only for important source
                moments selected as SOURCE_ANCHOR / PLAY_SOURCE.

                Static NARRATION is still valid when a deliberate freeze genuinely
                creates more impact, clarity or suspense. Do not reject it merely
                because it is static.

                Preserve iconic dialogue, attack calls, transformations, impact
                sounds, reactions, screams, music drops, or reveals with PLAY_SOURCE
                when they materially improve the moment.

                SOURCE_ANCHOR beats are protected original-audio ranges. Every SOURCE_ANCHOR must be represented by PLAY_SOURCE. NARRATION_OVER_SOURCE must not overlap them.

                COMPRESSIBLE_GAP beats are the preferred places to use concise
                NARRATION_OVER_SOURCE that bridges time and explains only what the
                viewer needs before the next source anchor.

                This anchor/gap separation is mandatory. AI already made the editorial decision when it selected the anchors.

                Use NARRATION_OVER_SOURCE when narration adds useful anticipation,
                interpretation, theory, character meaning, power implication or
                connective clarity.

                Avoid narrating information that the viewer can already understand
                perfectly from strong source dialogue unless the narration adds value.

                Keep source runs coherent. Avoid unnecessary micro-cuts, rewinds or
                repetitive footage, but use additional cuts when they help preserve
                meaningful action/reaction beats.

                The shot-aware renderer can only reframe footage that YOU include in
                the creative plan. If an important reaction or fight beat is omitted
                from the plan, shot analysis cannot recover it later.

                The HOOK should generally appear early, but choose the opening that
                best serves the moment. A source cold open, moving narration or
                static narration are all valid.

                ============================================================
                ENDING COHERENCE
                ============================================================

                The ending must feel like the consequence or payoff of the SAME
                moment introduced by the hook.

                Before using ENGAGEMENT_CLOSE, ask:

                "Has the footage and narration immediately before this line actually
                established the idea this closing line is talking about?"

                If not, select the missing source/reaction/consequence footage before
                ending.

                Do not finish on a generic power question, theory or cliffhanger that
                the preceding scenes have not earned.

                ============================================================
                TECHNICAL RULES
                ============================================================

                Source anime footage always stays at 1.0x.

                Generated narration is rendered at 1.0x for the current validation pass.

                Every generated narration reference has a minimum rendered-time
                estimate in SCRIPT REFERENCES.

                For NARRATION_OVER_SOURCE, application code owns the exact source
                timing and source-window bookkeeping. You choose the narration reference
                and its story position; Java places it inside a derived COMPRESSIBLE_GAP.
                Never rely on looping or speeding up anime footage.

                Never invent or rewrite narration.

                scriptTextRef must be one of:
                HOOK
                NARRATION_0
                NARRATION_1
                ...
                ENGAGEMENT_CLOSE
                NONE

                PLAY_SOURCE uses NONE.

                PLAY_SOURCE must use valid source timestamps from the supplied source
                timeline. Application code derives sourceWindowIds from those timestamps.

                For NARRATION_OVER_SOURCE, timestamps and sourceWindowIds are application-owned
                and may be omitted or treated as placeholders in the AI response.

                For this current portrait-first render pass, request
                PORTRAIT_CENTER for VIDEO scenes. Shot-aware visual analysis will
                later choose more precise left/center/right/pan framing from actual
                frames.

                The complete rendered video, including source footage, narration, hook and ending, must not exceed 180 seconds. Do not pad only to reach a duration target.

                Return JSON only.
                """;
    }

    private String userPrompt(
            SourceContent sourceContent,
            MomentStoryStrategy strategy,
            AnimeMomentHookScript script,
            AnimeMomentHookStoryPlan storyPlan,
            List<SourceSegment> storySegments,
            List<AnimeSourceWindow> windows,
            String visualTimeline
    ) {
        return """
                Build the executable anime Moment Hook edit plan.

                TITLE:
                %s

                RETENTION STYLE:
                %s

                ENDING STYLE:
                %s

                CORE FACT:
                %s

                STORY HOOK:
                %s

                STORY BEATS:
                %s

                CREATIVE ANGLE:
                %s

                EPISODE SIGNIFICANCE:
                %s

                ENGAGEMENT CLOSE:
                %s

                STORY COMPRESSION PLAN:
                %s

                SCRIPT REFERENCES:
                %s

                SOURCE WINDOWS:
                %s

                VISUAL TIMELINE:
                %s

                The VISUAL TIMELINE was created from representative chronological
                frames sampled from the same candidate source range. Its timestamps
                are authoritative source-shot timestamps; its descriptions are visual
                observations to help you understand action, reactions, impacts,
                reveals, positioning and aftermath that subtitles may not describe.

                Use the VISUAL TIMELINE together with SOURCE WINDOWS. Do not treat
                subtitles as the only source of story information.

                ============================================================
                EDITING GOAL
                ============================================================

                Make the strongest complete edit you can from this moment.

                Do NOT optimize for the shortest runtime.

                If the selected story range contains enough meaningful setup, fight,
                reactions, escalation, explanation and payoff to support a longer
                Short, preserve that story. A coherent story compression can
                be stronger than a 45-60 second highlight montage when the source earns
                it. There is no minimum and no requirement to pad.

                Let SOURCE_ANCHOR footage carry the story with original anime audio.

                Use NARRATION_OVER_SOURCE only across COMPRESSIBLE_GAP material. Before the next SOURCE_ANCHOR, tease or frame what is coming without explaining the reveal, reversal, power mechanic, or payoff that the source anchor itself is about to deliver.

                A static narration opening is valid.
                A moving narration opening is valid.
                A PLAY_SOURCE cold open is valid.

                When useful moving footage exists, prefer moving narration over a
                long static hold unless the freeze itself is creatively stronger.

                Cover the important story beats needed to make the hook and ending
                belong to one continuous mini-story.

                Strongly prefer showing:
                - the setup/reveal,
                - the central action or clash,
                - important reaction footage,
                - the immediate consequence/escalation,
                - any power explanation that changes the meaning of the fight,
                - and the payoff that makes the ending line make sense

                when those beats are present in the selected source.

                Preserve chronological cause-and-effect. Do not jump from one anchor
                to a much later anchor when an intervening COMPRESSIBLE_GAP needs a
                short narration bridge for the viewer to understand what changed.

                There is no mandatory scene order beyond technical scene ordering,
                and there are no episode-specific lines that must be preserved.

                The SOURCE_ANCHOR selections already encode the AI editorial decision about what original anime audio matters. Preserve them with PLAY_SOURCE.

                Keep source footage at natural 1.0x.

                Generated narration is rendered at 1.0x for this validation pass.

                Respect the minimum rendered-time estimate shown beside each
                narration reference.

                For NARRATION_OVER_SOURCE, do not solve source timing. Application code
                places the narration inside chronological COMPRESSIBLE_GAP footage and
                derives the matching sourceWindowIds.

                For PLAY_SOURCE, choose the source timestamps you want preserved.

                Request PORTRAIT_CENTER for VIDEO scenes in this pass.

                Before returning, verify that the engagement close is supported by
                the immediately preceding story and does not introduce a disconnected
                idea at the end.

                Return a clean, renderable plan without padding.
                """.formatted(
                value(sourceContent.getTitle()),
                value(strategy.retentionStyle()),
                value(strategy.endingStyle()),
                value(strategy.coreFact()),
                value(strategy.hook()),
                buildStoryBeats(strategy.storyBeats()),
                value(strategy.creativeAngle()),
                value(strategy.episodeSignificance()),
                value(strategy.engagementClose()),
                buildStoryCompressionPlan(storyPlan, storySegments),
                buildScript(script),
                buildWindows(windows),
                visualTimeline == null || visualTimeline.isBlank()
                        ? "(visual timeline unavailable)"
                        : visualTimeline
        );
    }

    private String buildStoryCompressionPlan(
            AnimeMomentHookStoryPlan storyPlan,
            List<SourceSegment> storySegments
    ) {
        if (storyPlan == null) {
            return "(story-compression plan unavailable; infer source anchors from the supplied windows and story)";
        }

        Map<Long, SourceSegment> bySegmentId =
                sourceSegmentsById(storySegments);

        StringBuilder result = new StringBuilder();
        result.append("Narrative range: ")
                .append(storyPlan.narrativeStartSegmentId())
                .append(" -> ")
                .append(storyPlan.narrativeEndSegmentId())
                .append('\n')
                .append("Story arc: ")
                .append(value(storyPlan.storyArc()))
                .append('\n')
                .append("IMPORTANT: the source-time ranges printed below are the exact execution boundaries for story beats. ")
                .append("NARRATION_OVER_SOURCE must be fully contained inside a COMPRESSIBLE_GAP range and must never cross into SOURCE_ANCHOR time.")
                .append('\n');

        if (storyPlan.beats() != null) {
            for (AnimeMomentHookStoryBeat beat : storyPlan.beats()) {
                if (beat == null) {
                    continue;
                }

                SourceSegment startSegment = bySegmentId.get(beat.startSegmentId());
                SourceSegment endSegment = bySegmentId.get(beat.endSegmentId());

                result.append("BEAT ")
                        .append(beat.order())
                        .append(" | ")
                        .append(value(beat.type()))
                        .append(" | ")
                        .append(value(beat.role()))
                        .append(" | segments ")
                        .append(beat.startSegmentId())
                        .append('-')
                        .append(beat.endSegmentId());

                if (hasUsableTiming(startSegment) && hasUsableTiming(endSegment)) {
                    result.append(" | exact source time ")
                            .append(format(startSegment.getStartTimeSeconds()))
                            .append('-')
                            .append(format(endSegment.getEndTimeSeconds()));
                }

                result.append(" | ")
                        .append(value(beat.summary()))
                        .append(" | intent: ")
                        .append(value(beat.editorialIntent()))
                        .append('\n');
            }
        }

        return result.toString().trim();
    }

    private String buildAllowedNarrationGapRanges(
            AnimeMomentHookStoryPlan storyPlan,
            List<SourceSegment> storySegments
    ) {
        if (storyPlan == null
                || storyPlan.beats() == null
                || storyPlan.beats().isEmpty()) {
            return "(none supplied)";
        }

        Map<Long, SourceSegment> bySegmentId =
                sourceSegmentsById(storySegments);

        SourceSegment narrativeStart =
                bySegmentId.get(storyPlan.narrativeStartSegmentId());
        SourceSegment narrativeEnd =
                bySegmentId.get(storyPlan.narrativeEndSegmentId());

        if (!hasUsableTiming(narrativeStart) || !hasUsableTiming(narrativeEnd)) {
            return "(exact narrative timing unavailable)";
        }

        List<ProtectedAnchorRange> anchors = new ArrayList<>();
        for (AnimeMomentHookStoryBeat beat : storyPlan.beats()) {
            if (beat == null
                    || !"SOURCE_ANCHOR".equals(
                    value(beat.type()).toUpperCase(Locale.ROOT))) {
                continue;
            }

            SourceSegment startSegment = bySegmentId.get(beat.startSegmentId());
            SourceSegment endSegment = bySegmentId.get(beat.endSegmentId());
            if (!hasUsableTiming(startSegment) || !hasUsableTiming(endSegment)) {
                continue;
            }

            anchors.add(new ProtectedAnchorRange(
                    startSegment.getStartTimeSeconds(),
                    endSegment.getEndTimeSeconds()
            ));
        }

        anchors.sort(
                java.util.Comparator.comparingDouble(
                        ProtectedAnchorRange::startTimeSeconds
                )
        );

        StringBuilder result = new StringBuilder();
        double cursor = narrativeStart.getStartTimeSeconds();
        double narrativeEndSeconds = narrativeEnd.getEndTimeSeconds();

        for (ProtectedAnchorRange anchor : anchors) {
            if (anchor.startTimeSeconds() > cursor + 0.05) {
                result.append(format(cursor))
                        .append('-')
                        .append(format(anchor.startTimeSeconds()))
                        .append('\n');
            }
            cursor = Math.max(cursor, anchor.endTimeSeconds());
        }

        if (cursor < narrativeEndSeconds - 0.05) {
            result.append(format(cursor))
                    .append('-')
                    .append(format(narrativeEndSeconds))
                    .append('\n');
        }

        return result.length() == 0
                ? "(no non-anchor source time is available; do not use NARRATION_OVER_SOURCE)"
                : result.toString().trim();
    }

    private Map<Long, SourceSegment> sourceSegmentsById(
            List<SourceSegment> segments
    ) {
        if (segments == null || segments.isEmpty()) {
            return Map.of();
        }

        return segments.stream()
                .filter(segment -> segment != null && segment.getId() != null)
                .collect(Collectors.toMap(
                        SourceSegment::getId,
                        Function.identity(),
                        (first, second) -> first
                ));
    }

    private boolean hasUsableTiming(SourceSegment segment) {
        return segment != null
                && segment.getStartTimeSeconds() != null
                && segment.getEndTimeSeconds() != null
                && segment.getEndTimeSeconds() > segment.getStartTimeSeconds();
    }

    private String buildStoryBeats(List<String> storyBeats) {
        if (storyBeats == null || storyBeats.isEmpty()) {
            return "(none supplied)";
        }

        StringBuilder result = new StringBuilder();

        for (int index = 0; index < storyBeats.size(); index++) {
            result.append(index + 1)
                    .append(". ")
                    .append(value(storyBeats.get(index)))
                    .append('\n');
        }

        return result.toString().trim();
    }

    private String buildScript(AnimeMomentHookScript script) {
        StringBuilder result = new StringBuilder();

        appendScriptReference(
                result,
                "HOOK",
                script.hook()
        );

        for (int index = 0;
             index < script.narrationBlocks().size();
             index++) {

            appendScriptReference(
                    result,
                    "NARRATION_" + index,
                    script.narrationBlocks().get(index)
            );
        }

        appendScriptReference(
                result,
                "ENGAGEMENT_CLOSE",
                script.engagementClose()
        );

        return result.toString();
    }

    private void appendScriptReference(
            StringBuilder result,
            String ref,
            String text
    ) {
        result.append(ref)
                .append(" [minimum rendered seconds: ")
                .append(minimumPlannedNarrationSeconds(text))
                .append("]: ")
                .append(text)
                .append('\n');
    }

    private String buildWindows(List<AnimeSourceWindow> windows) {
        if (windows == null || windows.isEmpty()) {
            return "(none supplied)";
        }

        StringBuilder result = new StringBuilder();

        for (AnimeSourceWindow window : windows) {

            result.append(window.id())
                    .append(' ')
                    .append(window.type())
                    .append(" segments=")
                    .append(window.segmentIds())
                    .append(' ')
                    .append(format(window.startTimeSeconds()))
                    .append('-')
                    .append(format(window.endTimeSeconds()))
                    .append('\n')
                    .append(value(window.transcript()))
                    .append('\n');

            if ("VISUAL_GAP".equals(window.type())) {
                result.append("Previous dialogue: ")
                        .append(value(window.previousDialogue()))
                        .append('\n')
                        .append("Next dialogue: ")
                        .append(value(window.nextDialogue()))
                        .append('\n');
            }

            result.append('\n');
        }

        return result.toString().trim();
    }

    /**
     * AI owns editorial choices (which source clips matter and which narration
     * reference belongs in the story). Application code owns renderer bookkeeping.
     *
     * In particular:
     * - PLAY_SOURCE keeps the AI-selected timestamps, but sourceWindowIds are derived
     *   from the actual overlapped windows.
     * - NARRATION_OVER_SOURCE ignores AI timing/window metadata completely. Narration
     *   is placed into chronological COMPRESSIBLE_GAP footage derived from the
     *   AI-selected SOURCE_ANCHORs.
     *
     * This prevents prompt/schema bookkeeping mistakes from becoming creative-plan
     * failures while preserving the AI's editorial decisions.
     */
    AnimeMomentHookCreativePlan resolveApplicationOwnedMovingMetadata(
            AnimeMomentHookCreativePlan plan,
            List<AnimeSourceWindow> windows,
            AnimeMomentHookScript script,
            AnimeMomentHookStoryPlan storyPlan,
            List<SourceSegment> storySegments
    ) {
        if (plan == null || plan.scenes() == null) {
            return plan;
        }

        List<AnimeSourceWindow> safeWindows =
                windows == null ? List.of() : windows;

        List<AnimeMomentHookCreativeScene> normalizedScenes =
                normalizePlaySourceTimeline(
                        plan.scenes(),
                        safeWindows
                );

        Map<String, String> refs =
                scriptReferences(script);

        List<ProtectedAnchorRange> narrationGaps =
                applicationNarrationGapRanges(
                        storyPlan,
                        safeWindows,
                        storySegments
                );

        double[] narrationGapCursors = new double[narrationGaps.size()];
        for (int index = 0; index < narrationGaps.size(); index++) {
            narrationGapCursors[index] = narrationGaps.get(index).startTimeSeconds();
        }

        List<AnimeMomentHookCreativeScene> resolved =
                new ArrayList<>(normalizedScenes.size());

        for (int sceneIndex = 0; sceneIndex < normalizedScenes.size(); sceneIndex++) {
            AnimeMomentHookCreativeScene scene = normalizedScenes.get(sceneIndex);
            if (scene == null) {
                throw new IllegalStateException(
                        "Anime creative scene cannot be null"
                );
            }

            if ("PLAY_SOURCE".equals(scene.type())) {
                Double start = scene.sourceStartTimeSeconds();
                Double end = scene.sourceEndTimeSeconds();

                List<String> derivedWindowIds =
                        deriveWindowIdsForRange(
                                safeWindows,
                                start,
                                end
                        );

                Integer duration = scene.durationSeconds();
                if (start != null && end != null && end > start) {
                    duration = Math.max(
                            1,
                            (int) Math.ceil(end - start)
                    );
                }

                resolved.add(copyScene(
                        scene,
                        "PLAY_SOURCE",
                        duration,
                        derivedWindowIds,
                        start,
                        end
                ));
                continue;
            }

            if ("NARRATION_OVER_SOURCE".equals(scene.type())) {
                String ref = value(scene.scriptTextRef()).isBlank()
                        ? "NONE"
                        : scene.scriptTextRef();

                String narrationText = refs.getOrDefault(ref, "");
                int requiredSeconds =
                        minimumPlannedNarrationSeconds(narrationText);

                Double previousSourceEnd =
                        previousPlaySourceEnd(normalizedScenes, sceneIndex);
                Double nextSourceStart =
                        nextPlaySourceStart(normalizedScenes, sceneIndex);

                int selectedGapIndex = selectNarrationGap(
                        narrationGaps,
                        narrationGapCursors,
                        previousSourceEnd,
                        nextSourceStart,
                        requiredSeconds
                );

                if (selectedGapIndex >= 0) {
                    ProtectedAnchorRange selectedGap =
                            narrationGaps.get(selectedGapIndex);

                    double lowerBound = previousSourceEnd == null
                            ? selectedGap.startTimeSeconds()
                            : Math.max(selectedGap.startTimeSeconds(), previousSourceEnd);
                    double upperBound = nextSourceStart == null
                            ? selectedGap.endTimeSeconds()
                            : Math.min(selectedGap.endTimeSeconds(), nextSourceStart);

                    double start = Math.max(
                            narrationGapCursors[selectedGapIndex],
                            lowerBound
                    );
                    double available = Math.max(0.0, upperBound - start);
                    double end = start + Math.min(requiredSeconds, available);

                    List<String> derivedWindowIds =
                            deriveWindowIdsForRange(
                                    safeWindows,
                                    start,
                                    end
                            );

                    if (!derivedWindowIds.isEmpty() && end > start + 0.01) {
                        narrationGapCursors[selectedGapIndex] = end;

                        resolved.add(copyScene(
                                scene,
                                "NARRATION_OVER_SOURCE",
                                requiredSeconds,
                                derivedWindowIds,
                                start,
                                end
                        ));
                    } else {
                        Double setupFrame =
                                narrationSetupFrame(
                                        normalizedScenes,
                                        sceneIndex
                                );

                        resolved.add(copyScene(
                                scene,
                                "NARRATION",
                                requiredSeconds,
                                List.of(),
                                setupFrame,
                                setupFrame
                        ));
                    }
                } else {
                    // No connective moving footage exists. Preserve narration as a
                    // static setup immediately before the upcoming source section
                    // rather than letting AI invent source timing or overwriting
                    // protected source audio.
                    Double setupFrame =
                            narrationSetupFrame(
                                    normalizedScenes,
                                    sceneIndex
                            );

                    resolved.add(copyScene(
                            scene,
                            "NARRATION",
                            requiredSeconds,
                            List.of(),
                            setupFrame,
                            setupFrame
                    ));
                }
                continue;
            }

            // Standalone narration should prefer real moving non-anchor footage
            // whenever the story provides it. SOURCE_ANCHOR audio remains protected;
            // NARRATION_OVER_SOURCE intentionally mutes only the non-anchor source
            // audio and replaces it with generated narration.
            if ("NARRATION".equals(scene.type()) || "END".equals(scene.type())) {
                String ref = value(scene.scriptTextRef()).isBlank()
                        ? "NONE"
                        : scene.scriptTextRef();
                String narrationText = refs.getOrDefault(ref, "");
                int duration = Math.max(
                        1,
                        minimumPlannedNarrationSeconds(narrationText)
                );

                if ("NARRATION".equals(scene.type())) {
                    Double previousSourceEnd =
                            previousPlaySourceEnd(normalizedScenes, sceneIndex);
                    Double nextSourceStart =
                            nextPlaySourceStart(normalizedScenes, sceneIndex);

                    int selectedGapIndex = selectNarrationGap(
                            narrationGaps,
                            narrationGapCursors,
                            previousSourceEnd,
                            nextSourceStart,
                            duration
                    );

                    // The opening hook commonly sits before the first source anchor,
                    // so there may be no chronological gap before it. In that one
                    // case, use an otherwise-unused non-anchor range as teaser visual
                    // footage rather than freezing a frame. The story itself still
                    // begins from the original first anchor immediately afterward.
                    if (selectedGapIndex < 0 && "HOOK".equals(ref)) {
                        selectedGapIndex = selectAnyNarrationGap(
                                narrationGaps,
                                narrationGapCursors,
                                duration
                        );
                    }

                    if (selectedGapIndex >= 0) {
                        ProtectedAnchorRange selectedGap =
                                narrationGaps.get(selectedGapIndex);

                        double lowerBound = previousSourceEnd == null
                                ? selectedGap.startTimeSeconds()
                                : Math.max(selectedGap.startTimeSeconds(), previousSourceEnd);
                        double upperBound = nextSourceStart == null
                                ? selectedGap.endTimeSeconds()
                                : Math.min(selectedGap.endTimeSeconds(), nextSourceStart);

                        if ("HOOK".equals(ref)
                                && upperBound - Math.max(
                                narrationGapCursors[selectedGapIndex],
                                lowerBound
                        ) + 0.01 < duration) {
                            lowerBound = selectedGap.startTimeSeconds();
                            upperBound = selectedGap.endTimeSeconds();
                        }

                        double sourceStart = Math.max(
                                narrationGapCursors[selectedGapIndex],
                                lowerBound
                        );
                        double sourceEnd = sourceStart + duration;

                        if (sourceEnd <= upperBound + 0.01) {
                            List<String> derivedWindowIds =
                                    deriveWindowIdsForRange(
                                            safeWindows,
                                            sourceStart,
                                            sourceEnd
                                    );

                            if (!derivedWindowIds.isEmpty()) {
                                narrationGapCursors[selectedGapIndex] = sourceEnd;

                                resolved.add(copyScene(
                                        scene,
                                        "NARRATION_OVER_SOURCE",
                                        duration,
                                        derivedWindowIds,
                                        sourceStart,
                                        sourceEnd
                                ));
                                continue;
                            }
                        }
                    }
                }

                Double sourceStart = scene.sourceStartTimeSeconds();
                Double sourceEnd = scene.sourceEndTimeSeconds();

                if ("NARRATION".equals(scene.type()) && sourceStart == null) {
                    sourceStart = narrationSetupFrame(
                            normalizedScenes,
                            sceneIndex
                    );
                    sourceEnd = sourceStart;
                }

                resolved.add(copyScene(
                        scene,
                        scene.type(),
                        duration,
                        List.of(),
                        sourceStart,
                        sourceEnd
                ));
                continue;
            }

            resolved.add(scene);
        }

        int estimatedDuration = resolved.stream()
                .filter(java.util.Objects::nonNull)
                .map(AnimeMomentHookCreativeScene::durationSeconds)
                .filter(java.util.Objects::nonNull)
                .mapToInt(Integer::intValue)
                .sum();

        return new AnimeMomentHookCreativePlan(
                estimatedDuration,
                List.copyOf(resolved)
        );
    }

    private List<AnimeMomentHookCreativeScene> normalizePlaySourceTimeline(
            List<AnimeMomentHookCreativeScene> scenes,
            List<AnimeSourceWindow> windows
    ) {
        if (scenes == null || scenes.isEmpty()) {
            return List.of();
        }

        List<AnimeMomentHookCreativeScene> normalized =
                new ArrayList<>(scenes.size());

        Double previousSourceEnd = null;

        for (AnimeMomentHookCreativeScene scene : scenes) {
            if (scene == null || !"PLAY_SOURCE".equals(scene.type())) {
                normalized.add(scene);
                continue;
            }

            Double start = scene.sourceStartTimeSeconds();
            Double end = scene.sourceEndTimeSeconds();

            if (start == null || end == null || end <= start) {
                normalized.add(scene);
                continue;
            }

            double normalizedStart = start;

            if (previousSourceEnd != null
                    && normalizedStart < previousSourceEnd - 0.01) {
                normalizedStart = previousSourceEnd;
            }

            // The entire later source selection was already shown by an earlier
            // PLAY_SOURCE scene. Dropping it avoids replay/backtracking while
            // preserving the union of AI-selected source footage.
            if (end <= normalizedStart + 0.01) {
                continue;
            }

            List<String> derivedWindowIds =
                    deriveWindowIdsForRange(
                            windows,
                            normalizedStart,
                            end
                    );

            normalized.add(copyScene(
                    scene,
                    "PLAY_SOURCE",
                    Math.max(1, (int) Math.ceil(end - normalizedStart)),
                    derivedWindowIds,
                    normalizedStart,
                    end
            ));

            previousSourceEnd = end;
        }

        return List.copyOf(normalized);
    }

    private Double narrationSetupFrame(
            List<AnimeMomentHookCreativeScene> scenes,
            int sceneIndex
    ) {
        Double nextSourceStart =
                nextPlaySourceStart(scenes, sceneIndex);

        if (nextSourceStart != null) {
            return nextSourceStart;
        }

        return previousPlaySourceEnd(scenes, sceneIndex);
    }

    private Double previousPlaySourceEnd(
            List<AnimeMomentHookCreativeScene> scenes,
            int sceneIndex
    ) {
        for (int index = sceneIndex - 1; index >= 0; index--) {
            AnimeMomentHookCreativeScene candidate = scenes.get(index);
            if (candidate != null
                    && "PLAY_SOURCE".equals(candidate.type())
                    && candidate.sourceEndTimeSeconds() != null) {
                return candidate.sourceEndTimeSeconds();
            }
        }
        return null;
    }

    private Double nextPlaySourceStart(
            List<AnimeMomentHookCreativeScene> scenes,
            int sceneIndex
    ) {
        for (int index = sceneIndex + 1; index < scenes.size(); index++) {
            AnimeMomentHookCreativeScene candidate = scenes.get(index);
            if (candidate != null
                    && "PLAY_SOURCE".equals(candidate.type())
                    && candidate.sourceStartTimeSeconds() != null) {
                return candidate.sourceStartTimeSeconds();
            }
        }
        return null;
    }

    private int selectNarrationGap(
            List<ProtectedAnchorRange> gaps,
            double[] cursors,
            Double previousSourceEnd,
            Double nextSourceStart,
            int requiredSeconds
    ) {
        int bestFallback = -1;
        double bestFallbackAvailable = -1.0;

        for (int gapIndex = 0; gapIndex < gaps.size(); gapIndex++) {
            ProtectedAnchorRange gap = gaps.get(gapIndex);

            double lowerBound = previousSourceEnd == null
                    ? gap.startTimeSeconds()
                    : Math.max(gap.startTimeSeconds(), previousSourceEnd);
            double upperBound = nextSourceStart == null
                    ? gap.endTimeSeconds()
                    : Math.min(gap.endTimeSeconds(), nextSourceStart);

            double start = Math.max(cursors[gapIndex], lowerBound);
            double available = upperBound - start;

            if (available <= 0.01) {
                continue;
            }

            if (available + 0.01 >= requiredSeconds) {
                return gapIndex;
            }

            if (available > bestFallbackAvailable) {
                bestFallbackAvailable = available;
                bestFallback = gapIndex;
            }
        }

        return bestFallback;
    }

    private int selectAnyNarrationGap(
            List<ProtectedAnchorRange> gaps,
            double[] cursors,
            int requiredSeconds
    ) {
        for (int gapIndex = 0; gapIndex < gaps.size(); gapIndex++) {
            ProtectedAnchorRange gap = gaps.get(gapIndex);
            double start = Math.max(
                    cursors[gapIndex],
                    gap.startTimeSeconds()
            );
            double available = gap.endTimeSeconds() - start;

            if (available + 0.01 >= requiredSeconds) {
                return gapIndex;
            }
        }

        return -1;
    }

    private AnimeMomentHookCreativeScene copyScene(
            AnimeMomentHookCreativeScene source,
            String type,
            Integer durationSeconds,
            List<String> sourceWindowIds,
            Double sourceStartTimeSeconds,
            Double sourceEndTimeSeconds
    ) {
        return new AnimeMomentHookCreativeScene(
                source.order(),
                type,
                durationSeconds,
                sourceWindowIds == null ? List.of() : List.copyOf(sourceWindowIds),
                source.scriptTextRef(),
                source.voiceoverText(),
                source.captionText(),
                sourceStartTimeSeconds,
                sourceEndTimeSeconds,
                source.framing()
        );
    }

    private List<String> deriveWindowIdsForRange(
            List<AnimeSourceWindow> windows,
            Double start,
            Double end
    ) {
        if (windows == null
                || windows.isEmpty()
                || start == null
                || end == null
                || end <= start) {
            return List.of();
        }

        return windows.stream()
                .filter(window ->
                        window.startTimeSeconds() < end - 0.01
                                && window.endTimeSeconds() > start + 0.01)
                .map(AnimeSourceWindow::id)
                .toList();
    }

    private List<ProtectedAnchorRange> applicationNarrationGapRanges(
            AnimeMomentHookStoryPlan storyPlan,
            List<AnimeSourceWindow> windows,
            List<SourceSegment> storySegments
    ) {
        if (storyPlan == null || storySegments == null || storySegments.isEmpty()) {
            return List.of();
        }

        Map<Long, SourceSegment> bySegmentId =
                sourceSegmentsById(storySegments);

        SourceSegment narrativeStart =
                bySegmentId.get(storyPlan.narrativeStartSegmentId());
        SourceSegment narrativeEnd =
                bySegmentId.get(storyPlan.narrativeEndSegmentId());

        if (!hasUsableTiming(narrativeStart) || !hasUsableTiming(narrativeEnd)) {
            return List.of();
        }

        List<ProtectedAnchorRange> anchors =
                new ArrayList<>(
                        sourceAnchorRanges(
                                storyPlan,
                                windows,
                                storySegments
                        )
                );

        anchors.sort(
                java.util.Comparator.comparingDouble(
                        ProtectedAnchorRange::startTimeSeconds
                )
        );

        List<ProtectedAnchorRange> gaps = new ArrayList<>();
        double cursor = narrativeStart.getStartTimeSeconds();
        double end = narrativeEnd.getEndTimeSeconds();

        for (ProtectedAnchorRange anchor : anchors) {
            if (anchor.startTimeSeconds() > cursor + 0.05) {
                gaps.add(new ProtectedAnchorRange(
                        cursor,
                        anchor.startTimeSeconds()
                ));
            }
            cursor = Math.max(cursor, anchor.endTimeSeconds());
        }

        if (cursor < end - 0.05) {
            gaps.add(new ProtectedAnchorRange(cursor, end));
        }

        return List.copyOf(gaps);
    }

    CreativePlan validateAndConvert(
            AnimeMomentHookCreativePlan plan,
            List<AnimeSourceWindow> windows,
            AnimeMomentHookScript script
    ) {
        return validateAndConvert(plan, windows, script, null, null);
    }

    CreativePlan validateAndConvert(
            AnimeMomentHookCreativePlan plan,
            List<AnimeSourceWindow> windows,
            AnimeMomentHookScript script,
            AnimeMomentHookStoryPlan storyPlan
    ) {
        return validateAndConvert(plan, windows, script, storyPlan, null);
    }

    CreativePlan validateAndConvert(
            AnimeMomentHookCreativePlan plan,
            List<AnimeSourceWindow> windows,
            AnimeMomentHookScript script,
            AnimeMomentHookStoryPlan storyPlan,
            List<SourceSegment> storySegments
    ) {
        if (plan == null || plan.scenes() == null || plan.scenes().isEmpty()) {
            throw new IllegalStateException(
                    "Anime creative plan must contain scenes"
            );
        }

        if (plan.estimatedDurationSeconds() == null
                || plan.estimatedDurationSeconds() <= 0) {
            throw new IllegalStateException(
                    "Anime creative plan duration must be positive"
            );
        }

        if (plan.estimatedDurationSeconds()
                > AnimeShortMode.MOMENT_HOOK.maximumDurationSeconds()) {
            throw new IllegalStateException(
                    "Anime creative plan exceeds "
                            + AnimeShortMode.MOMENT_HOOK.maximumDurationSeconds()
                            + " seconds"
            );
        }

        if (plan.scenes().size()
                > AnimeShortMode.MOMENT_HOOK.maximumScenes()) {
            throw new IllegalStateException(
                    "Anime creative plan exceeds "
                            + AnimeShortMode.MOMENT_HOOK.maximumScenes()
                            + " scenes"
            );
        }

        List<AnimeSourceWindow> safeWindows =
                windows == null ? List.of() : windows;

        Map<String, AnimeSourceWindow> byId =
                safeWindows.stream()
                        .collect(
                                Collectors.toMap(
                                        AnimeSourceWindow::id,
                                        Function.identity()
                                )
                        );

        Map<String, String> scriptRefs =
                scriptReferences(script);

        List<ProtectedAnchorRange> protectedAnchorRanges =
                sourceAnchorRanges(
                        storyPlan,
                        safeWindows,
                        storySegments
                );

        List<CreativeScene> converted =
                new ArrayList<>();

        List<ProtectedAnchorRange> playSourceRanges =
                new ArrayList<>();

        Set<Integer> sceneOrders =
                new LinkedHashSet<>();

        int previousOrder =
                Integer.MIN_VALUE;

        int endCount = 0;

        for (int index = 0;
             index < plan.scenes().size();
             index++) {

            AnimeMomentHookCreativeScene scene =
                    plan.scenes().get(index);

            if (scene == null
                    || !ALLOWED_TYPES.contains(scene.type())) {
                throw new IllegalStateException(
                        "Unsupported anime creative scene type"
                );
            }

            if (scene.order() == null
                    || scene.order() < 0) {
                throw new IllegalStateException(
                        "Anime creative scene order must be non-negative"
                );
            }

            if (!sceneOrders.add(scene.order())) {
                throw new IllegalStateException(
                        "Duplicate anime creative scene order: "
                                + scene.order()
                );
            }

            if (scene.order() <= previousOrder) {
                throw new IllegalStateException(
                        "Anime creative scene orders must be strictly ascending"
                );
            }

            previousOrder =
                    scene.order();

            if (scene.durationSeconds() == null
                    || scene.durationSeconds() <= 0) {
                throw new IllegalStateException(
                        "Anime creative scene duration must be positive"
                );
            }

            boolean moving =
                    "PLAY_SOURCE".equals(scene.type())
                            || "NARRATION_OVER_SOURCE".equals(scene.type());

            if (moving) {
                validateMovingScene(
                        scene,
                        byId
                );
            }

            String ref =
                    value(scene.scriptTextRef()).isBlank()
                            ? "NONE"
                            : scene.scriptTextRef();

            if (!scriptRefs.containsKey(ref)) {
                throw new IllegalStateException(
                        "Unknown anime script reference: "
                                + ref
                );
            }

            String expectedText =
                    scriptRefs.get(ref);

            String effectiveType =
                    scene.type();

            int effectiveDurationSeconds =
                    scene.durationSeconds();

            Double effectiveSourceStart =
                    scene.sourceStartTimeSeconds();

            Double effectiveSourceEnd =
                    scene.sourceEndTimeSeconds();

            if (!"PLAY_SOURCE".equals(scene.type())) {

                int minimumNarrationSeconds =
                        minimumPlannedNarrationSeconds(
                                expectedText
                        );

                effectiveDurationSeconds =
                        Math.max(
                                effectiveDurationSeconds,
                                minimumNarrationSeconds
                        );

                if ("NARRATION_OVER_SOURCE".equals(scene.type())) {

                    double availableSeconds =
                            scene.sourceEndTimeSeconds()
                                    - scene.sourceStartTimeSeconds();

                    if (availableSeconds + 0.01
                            < minimumNarrationSeconds) {

                        /*
                         * Technical safety fallback only.
                         *
                         * The chosen moving range is shorter than the narration.
                         * Do not loop or speed up anime footage. Freeze the first
                         * chosen frame and keep the AI-selected narration.
                         */
                        effectiveType =
                                "NARRATION";

                        effectiveSourceEnd =
                                effectiveSourceStart;
                    }
                }

                validateGeneratedNarrationFit(
                        effectiveType,
                        ref,
                        effectiveDurationSeconds,
                        effectiveSourceStart,
                        effectiveSourceEnd,
                        expectedText
                );
            }

            if ("PLAY_SOURCE".equals(scene.type())) {

                if (!"NONE".equals(ref)) {
                    throw new IllegalStateException(
                            "PLAY_SOURCE must use scriptTextRef NONE"
                    );
                }

                if (!value(scene.voiceoverText()).isBlank()
                        || !value(scene.captionText()).isBlank()) {
                    throw new IllegalStateException(
                            "PLAY_SOURCE cannot contain generated narration"
                    );
                }

            } else if (
                    (
                            "NARRATION".equals(scene.type())
                                    || "NARRATION_OVER_SOURCE".equals(scene.type())
                                    || "END".equals(scene.type())
                    )
                            && "NONE".equals(ref)
            ) {
                throw new IllegalStateException(
                        scene.type()
                                + " requires an existing script reference"
                );
            }

            if ("END".equals(scene.type())) {

                endCount++;

                if (!"ENGAGEMENT_CLOSE".equals(ref)) {
                    throw new IllegalStateException(
                            "END must reference ENGAGEMENT_CLOSE"
                    );
                }

                if (index
                        != plan.scenes().size() - 1) {
                    throw new IllegalStateException(
                            "END must be the final anime creative scene"
                    );
                }
            }

            String voiceoverText =
                    "PLAY_SOURCE".equals(effectiveType)
                            ? null
                            : expectedText;

            String captionText =
                    "PLAY_SOURCE".equals(effectiveType)
                            ? null
                            : expectedText;

            List<Long> segmentIds =
                    resolveSegmentIds(
                            scene.sourceWindowIds(),
                            byId
                    );

            if ("NARRATION_OVER_SOURCE".equals(effectiveType)
                    && overlapsProtectedAnchor(
                    effectiveSourceStart,
                    effectiveSourceEnd,
                    protectedAnchorRanges
            )) {
                throw new IllegalStateException(
                        "NARRATION_OVER_SOURCE cannot overlap protected SOURCE_ANCHOR footage"
                );
            }

            if ("PLAY_SOURCE".equals(effectiveType)
                    && effectiveSourceStart != null
                    && effectiveSourceEnd != null) {
                playSourceRanges.add(
                        new ProtectedAnchorRange(
                                effectiveSourceStart,
                                effectiveSourceEnd
                        )
                );
            }

            CreativeFramingMode framing =
                    resolveFraming(scene);

            CreativeVisual visual =
                    new CreativeVisual(
                            CreativeVisualType.VIDEO,
                            null,
                            framing,
                            CreativeImageMotion.STATIC
                    );

            converted.add(
                    new CreativeScene(
                            scene.order(),
                            effectiveType,
                            effectiveDurationSeconds,
                            segmentIds,
                            segmentIds.isEmpty()
                                    ? null
                                    : segmentIds.get(0),
                            ref,
                            voiceoverText,
                            captionText,
                            false,
                            "ENGAGEMENT_CLOSE".equals(ref)
                                    ? "QUESTION"
                                    : "NORMAL",
                            null,
                            null,
                            null,
                            null,
                            effectiveSourceStart,
                            effectiveSourceEnd,
                            null,
                            null,
                            null,
                            "NARRATION".equals(effectiveType)
                                    ? effectiveSourceStart
                                    : null,
                            visual
                    )
            );
        }

        for (ProtectedAnchorRange anchor : protectedAnchorRanges) {
            if (!isFullyCoveredByPlaySource(anchor, playSourceRanges)) {
                throw new IllegalStateException(
                        "Every SOURCE_ANCHOR must be fully preserved with PLAY_SOURCE. Missing protected source coverage for "
                                + format(anchor.startTimeSeconds())
                                + "-"
                                + format(anchor.endTimeSeconds())
                );
            }
        }

        if (endCount != 1) {
            throw new IllegalStateException(
                    "Anime creative plan must contain exactly one END scene"
            );
        }

        return new CreativePlan(
                plan.estimatedDurationSeconds(),
                List.copyOf(converted)
        );
    }

    private record ProtectedAnchorRange(
            double startTimeSeconds,
            double endTimeSeconds
    ) {
    }

    private List<ProtectedAnchorRange> sourceAnchorRanges(
            AnimeMomentHookStoryPlan storyPlan,
            List<AnimeSourceWindow> windows,
            List<SourceSegment> storySegments
    ) {
        if (storyPlan == null || storyPlan.beats() == null) {
            return List.of();
        }

        Map<Long, SourceSegment> bySegmentId =
                sourceSegmentsById(storySegments);

        if (!bySegmentId.isEmpty()) {
            List<ProtectedAnchorRange> precise = new ArrayList<>();

            for (AnimeMomentHookStoryBeat beat : storyPlan.beats()) {
                if (beat == null
                        || !"SOURCE_ANCHOR".equals(
                        value(beat.type()).toUpperCase(Locale.ROOT))) {
                    continue;
                }

                SourceSegment startSegment =
                        bySegmentId.get(beat.startSegmentId());
                SourceSegment endSegment =
                        bySegmentId.get(beat.endSegmentId());

                if (!hasUsableTiming(startSegment) || !hasUsableTiming(endSegment)) {
                    throw new IllegalStateException(
                            "SOURCE_ANCHOR references segments without usable timestamps"
                    );
                }

                precise.add(new ProtectedAnchorRange(
                        startSegment.getStartTimeSeconds(),
                        endSegment.getEndTimeSeconds()
                ));
            }

            return List.copyOf(precise);
        }

        // Backward-compatible fallback for unit tests/callers that only provide
        // source windows. Production Moment Hook planning supplies storySegments
        // and therefore uses the precise segment timestamps above.
        if (windows == null) {
            return List.of();
        }

        List<ProtectedAnchorRange> result = new ArrayList<>();

        for (AnimeMomentHookStoryBeat beat : storyPlan.beats()) {
            if (beat == null
                    || !"SOURCE_ANCHOR".equals(
                    value(beat.type()).toUpperCase(Locale.ROOT))) {
                continue;
            }

            int firstWindow = -1;
            int lastWindow = -1;
            for (int index = 0; index < windows.size(); index++) {
                AnimeSourceWindow window = windows.get(index);
                if (window.segmentIds().contains(beat.startSegmentId()) && firstWindow < 0) {
                    firstWindow = index;
                }
                if (window.segmentIds().contains(beat.endSegmentId())) {
                    lastWindow = index;
                }
            }

            if (firstWindow < 0 || lastWindow < firstWindow) {
                throw new IllegalStateException(
                        "SOURCE_ANCHOR references segments outside the supplied source windows"
                );
            }

            result.add(new ProtectedAnchorRange(
                    windows.get(firstWindow).startTimeSeconds(),
                    windows.get(lastWindow).endTimeSeconds()
            ));
        }

        return List.copyOf(result);
    }

    private boolean overlapsProtectedAnchor(
            Double start,
            Double end,
            List<ProtectedAnchorRange> anchors
    ) {
        if (start == null || end == null) {
            return false;
        }
        return anchors.stream().anyMatch(
                anchor -> start < anchor.endTimeSeconds() - 0.01
                        && end > anchor.startTimeSeconds() + 0.01
        );
    }

    private boolean isFullyCoveredByPlaySource(
            ProtectedAnchorRange anchor,
            List<ProtectedAnchorRange> playSourceRanges
    ) {
        List<ProtectedAnchorRange> overlaps = playSourceRanges.stream()
                .filter(range -> range.endTimeSeconds() > anchor.startTimeSeconds() + 0.01
                        && range.startTimeSeconds() < anchor.endTimeSeconds() - 0.01)
                .sorted(java.util.Comparator.comparingDouble(ProtectedAnchorRange::startTimeSeconds))
                .toList();

        double cursor = anchor.startTimeSeconds();
        for (ProtectedAnchorRange range : overlaps) {
            if (range.startTimeSeconds() > cursor + 0.05) {
                return false;
            }
            cursor = Math.max(cursor, range.endTimeSeconds());
            if (cursor >= anchor.endTimeSeconds() - 0.05) {
                return true;
            }
        }
        return cursor >= anchor.endTimeSeconds() - 0.05;
    }

    private CreativeFramingMode resolveFraming(
            AnimeMomentHookCreativeScene scene
    ) {
        String requested =
                value(scene.framing())
                        .toUpperCase(Locale.ROOT);

        if (!requested.isBlank()
                && !ALLOWED_FRAMINGS.contains(requested)) {
            throw new IllegalStateException(
                    "Unsupported anime framing: "
                            + requested
            );
        }

        /*
         * Portrait-center is only the base/fallback composition for this pass.
         * The media-worker shot analysis is responsible for real per-shot
         * left/center/right/pan decisions from actual frames.
         */
        return CreativeFramingMode.PORTRAIT_CENTER;
    }

    private void validateMovingScene(
            AnimeMomentHookCreativeScene scene,
            Map<String, AnimeSourceWindow> byId
    ) {
        if (scene.sourceWindowIds() == null
                || scene.sourceWindowIds().isEmpty()
                || scene.sourceStartTimeSeconds() == null
                || scene.sourceEndTimeSeconds() == null
                || scene.sourceEndTimeSeconds()
                <= scene.sourceStartTimeSeconds()) {

            throw new IllegalStateException(
                    "Moving anime scenes require windows and a valid source range"
            );
        }

        List<AnimeSourceWindow> selected =
                scene.sourceWindowIds()
                        .stream()
                        .map(byId::get)
                        .toList();

        if (selected.stream()
                .anyMatch(window -> window == null)) {
            throw new IllegalStateException(
                    "Moving anime scene references an unknown source window"
            );
        }

        double timelineStart =
                byId.values()
                        .stream()
                        .mapToDouble(AnimeSourceWindow::startTimeSeconds)
                        .min()
                        .orElseThrow();

        double timelineEnd =
                byId.values()
                        .stream()
                        .mapToDouble(AnimeSourceWindow::endTimeSeconds)
                        .max()
                        .orElseThrow();

        /*
         * sourceWindowIds are lineage/bookkeeping, not editorial boundaries.
         * AI selects the source clip by timestamp and application code derives the
         * overlapped windows. Allow a small natural-boundary pad around the first/last
         * transcript-backed window so action/reaction footage is not clipped merely
         * because subtitle windows start a fraction of a second later.
         */
        if (scene.sourceStartTimeSeconds() < timelineStart - 1.0
                || scene.sourceEndTimeSeconds() > timelineEnd + 1.0) {
            throw new IllegalStateException(
                    "Moving anime scene exceeds the supplied narrative source timeline"
            );
        }

        /*
         * This is bookkeeping, not an editorial rule.
         *
         * If a timestamp range crosses several supplied windows, all crossed
         * windows must be named so segment/source lineage stays accurate.
         */
        Set<String> selectedIds =
                Set.copyOf(
                        scene.sourceWindowIds()
                );

        boolean omittedCoveredWindow =
                byId.values()
                        .stream()
                        .anyMatch(
                                window ->
                                        window.startTimeSeconds()
                                                < scene.sourceEndTimeSeconds() - 0.01
                                                && window.endTimeSeconds()
                                                > scene.sourceStartTimeSeconds() + 0.01
                                                && !selectedIds.contains(window.id())
                        );

        if (omittedCoveredWindow) {
            throw new IllegalStateException(
                    "Moving anime ranges must name every source window they cover"
            );
        }
    }

    private void validateGeneratedNarrationFit(
            String type,
            String scriptTextRef,
            int durationSeconds,
            Double sourceStartTimeSeconds,
            Double sourceEndTimeSeconds,
            String text
    ) {
        int minimumSeconds =
                minimumPlannedNarrationSeconds(
                        text
                );

        if (durationSeconds < minimumSeconds) {
            throw new IllegalStateException(
                    type
                            + " "
                            + scriptTextRef
                            + " needs at least "
                            + minimumSeconds
                            + " planned seconds at 1.0x narration playback, but received "
                            + durationSeconds
            );
        }

        if (!"NARRATION_OVER_SOURCE".equals(type)) {
            return;
        }

        if (sourceStartTimeSeconds == null
                || sourceEndTimeSeconds == null) {
            throw new IllegalStateException(
                    "NARRATION_OVER_SOURCE requires a moving source range"
            );
        }

        double availableSeconds =
                sourceEndTimeSeconds
                        - sourceStartTimeSeconds;

        if (availableSeconds + 0.01
                < minimumSeconds) {
            throw new IllegalStateException(
                    "NARRATION_OVER_SOURCE "
                            + scriptTextRef
                            + " has only "
                            + format(availableSeconds)
                            + " seconds of moving footage but needs at least "
                            + minimumSeconds
                            + " seconds at 1.0x narration playback"
            );
        }
    }

    int minimumPlannedNarrationSeconds(
            String text
    ) {
        String normalized =
                value(text);

        if (normalized.isBlank()) {
            return 1;
        }

        int wordCount =
                normalized
                        .split("\\s+")
                        .length;

        double naturalSeconds =
                wordCount
                        / NATURAL_NARRATION_WORDS_PER_SECOND;

        double renderedSeconds =
                naturalSeconds
                        / NARRATION_PLAYBACK_RATE;

        return Math.max(
                1,
                (int) Math.ceil(
                        renderedSeconds
                                + NARRATION_FIT_SAFETY_SECONDS
                )
        );
    }

    private List<Long> resolveSegmentIds(
            List<String> ids,
            Map<String, AnimeSourceWindow> byId
    ) {
        if (ids == null) {
            return List.of();
        }

        Set<Long> result =
                new LinkedHashSet<>();

        ids.stream()
                .map(byId::get)
                .filter(java.util.Objects::nonNull)
                .forEach(
                        window ->
                                result.addAll(
                                        window.segmentIds()
                                )
                );

        return List.copyOf(result);
    }

    private Map<String, String> scriptReferences(
            AnimeMomentHookScript script
    ) {
        Map<String, String> refs =
                new HashMap<>();

        refs.put(
                "NONE",
                ""
        );

        refs.put(
                "HOOK",
                script.hook()
        );

        refs.put(
                "ENGAGEMENT_CLOSE",
                script.engagementClose()
        );

        for (int index = 0;
             index < script.narrationBlocks().size();
             index++) {

            refs.put(
                    "NARRATION_" + index,
                    script.narrationBlocks()
                            .get(index)
            );
        }

        return refs;
    }

    private Map<String, Object> responseSchema(
            AnimeMomentHookScript script
    ) {
        List<String> references =
                new ArrayList<>(
                        scriptReferences(
                                script
                        ).keySet()
                );

        Map<String, Object> properties =
                new HashMap<>();

        properties.put(
                "order",
                Map.of(
                        "type",
                        "integer"
                )
        );

        properties.put(
                "type",
                Map.of(
                        "type",
                        "string",
                        "enum",
                        List.of(
                                "PLAY_SOURCE",
                                "NARRATION_OVER_SOURCE",
                                "NARRATION",
                                "END"
                        )
                )
        );

        properties.put(
                "durationSeconds",
                Map.of(
                        "type",
                        "integer"
                )
        );

        properties.put(
                "sourceWindowIds",
                Map.of(
                        "type",
                        "array",
                        "items",
                        Map.of(
                                "type",
                                "string"
                        )
                )
        );

        properties.put(
                "scriptTextRef",
                Map.of(
                        "type",
                        "string",
                        "enum",
                        references
                )
        );

        properties.put(
                "sourceStartTimeSeconds",
                Map.of(
                        "type",
                        "number"
                )
        );

        properties.put(
                "sourceEndTimeSeconds",
                Map.of(
                        "type",
                        "number"
                )
        );

        properties.put(
                "framing",
                Map.of(
                        "type",
                        "string",
                        "enum",
                        List.of(
                                "PORTRAIT_CENTER"
                        )
                )
        );

        Map<String, Object> scene =
                Map.of(
                        "oneOf",
                        List.of(
                                sceneVariant(
                                        properties,
                                        List.of(
                                                "order",
                                                "type",
                                                "durationSeconds",
                                                "sourceWindowIds",
                                                "scriptTextRef",
                                                "sourceStartTimeSeconds",
                                                "sourceEndTimeSeconds",
                                                "framing"
                                        )
                                ),
                                sceneVariant(
                                        properties,
                                        List.of(
                                                "order",
                                                "type",
                                                "durationSeconds",
                                                "sourceWindowIds",
                                                "scriptTextRef",
                                                "sourceStartTimeSeconds",
                                                "sourceEndTimeSeconds",
                                                "framing"
                                        )
                                ),
                                sceneVariant(
                                        properties,
                                        List.of(
                                                "order",
                                                "type",
                                                "durationSeconds",
                                                "sourceWindowIds",
                                                "scriptTextRef",
                                                "sourceStartTimeSeconds",
                                                "framing"
                                        )
                                ),
                                sceneVariant(
                                        properties,
                                        List.of(
                                                "order",
                                                "type",
                                                "durationSeconds",
                                                "scriptTextRef",
                                                "framing"
                                        )
                                )
                        )
                );

        return Map.of(
                "type",
                "object",
                "properties",
                Map.of(
                        "estimatedDurationSeconds",
                        Map.of(
                                "type",
                                "integer"
                        ),
                        "scenes",
                        Map.of(
                                "type",
                                "array",
                                "items",
                                scene
                        )
                ),
                "required",
                List.of(
                        "estimatedDurationSeconds",
                        "scenes"
                )
        );
    }

    private Map<String, Object> sceneVariant(
            Map<String, Object> properties,
            List<String> required
    ) {
        return Map.of(
                "type",
                "object",
                "properties",
                properties,
                "required",
                required
        );
    }

    record VisualFrameAnalysis(
            int frameIndex,
            String visualDescription,
            String editorialRole,
            String continuityValue
    ) {
    }

    record VisualContextAnalysis(
            List<VisualFrameAnalysis> frames
    ) {
    }

    private String value(
            String value
    ) {
        return value == null
                ? ""
                : value.trim();
    }

    private String format(
            double value
    ) {
        return String.format(
                Locale.ROOT,
                "%.3f",
                value
        );
    }
}
