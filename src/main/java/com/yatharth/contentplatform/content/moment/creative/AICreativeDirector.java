package com.yatharth.contentplatform.content.moment.creative;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.moment.script.StoryScript;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.transcript.SelectedSegmentTranscriptTimingService;
import com.yatharth.contentplatform.source.transcript.TimedTranscriptSegment;
import com.yatharth.contentplatform.source.transcript.TimedTranscriptWord;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

@Component
@RequiredArgsConstructor
public class AICreativeDirector implements CreativeDirector {

    private static final int MIN_SCENES = 3;
    private static final int MAX_SCENES = 12;

    private static final int MIN_SCENE_DURATION_SECONDS = 1;
    private static final int MAX_SCENE_DURATION_SECONDS = 30;

    private static final int TARGET_DURATION_SECONDS = 60;
    private static final int DEVELOPMENT_MAX_DURATION_SECONDS = 180;

    private static final Set<String> ALLOWED_SCENE_TYPES = Set.of(
            "PLAY_SOURCE",
            "FREEZE_FRAME",
            "NARRATION",
            "END"
    );

    private static final Set<String> ALLOWED_CAPTION_STYLES = Set.of(
            "NORMAL",
            "EMPHASIS",
            "QUESTION"
    );

    private static final String HOOK_REF = "HOOK";
    private static final String ENDING_QUESTION_REF = "ENDING_QUESTION";
    private static final String NONE_REF = "NONE";
    private static final String NARRATION_PREFIX = "NARRATION_";

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;
    private final SelectedSegmentTranscriptTimingService transcriptTimingService;

    @Override
    public CreativePlan direct(
            SourceContent sourceContent,
            List<SourceSegment> selectedSourceSegments,
            MomentStoryStrategy strategy,
            StoryScript script
    ) {

        if (selectedSourceSegments == null ||
                selectedSourceSegments.isEmpty()) {

            throw new IllegalArgumentException(
                    "Selected source segments cannot be empty"
            );
        }

        if (strategy == null) {

            throw new IllegalArgumentException(
                    "Story strategy cannot be null"
            );
        }

        if (script == null) {

            throw new IllegalArgumentException(
                    "Story script cannot be null"
            );
        }

        /*
         * Word-level timing is generated only for the selected source
         * segments. The full transcript remains lightweight.
         */
        List<TimedTranscriptSegment> timedSegments =
                transcriptTimingService.createTimedSegments(
                        selectedSourceSegments
                );

        String sourceMaterial =
                buildTimedSourceMaterial(
                        timedSegments
                );

        String scriptMaterial =
                buildScriptReferences(
                        script
                );

        /*
         * V1 Creative Director philosophy:
         *
         * The source is the primary storytelling material.
         *
         * Narration is supporting material used for:
         *
         * - suspense
         * - transitions
         * - emotional emphasis
         * - interpretation
         * - reveals
         *
         * The director does NOT need to use every narration block.
         */
        String systemPrompt = """
                You are the Creative Director for a high-retention
                short-form video production system.

                Your job is to turn an existing story, selected source
                footage, and existing narration into an engaging visual
                edit timeline.

                You are NOT the script writer.

                You are NOT an explainer.

                You are the person deciding:

                "What should the viewer see, hear, and discover next?"

                Your primary objective is AUDIENCE RETENTION.

                The final video should feel like a compelling short-form
                documentary, thriller, dramatic story, mystery, emotional
                story, or other engaging format depending on the material.

                Do not make every story feel the same.

                ============================================================
                CORE CREATIVE PHILOSOPHY
                ============================================================

                SOURCE FIRST.

                The original source footage is the primary storytelling
                material.

                Narration is supporting material.

                Whenever the source itself communicates an important fact,
                event, reaction, or reveal clearly, prefer PLAY_SOURCE over
                explaining that information through narration.

                Do NOT turn the video into an AI voiceover essay.

                The viewer should spend meaningful time watching the
                original source.

                Narration should act as:

                - tension
                - anticipation
                - transition
                - emotional emphasis
                - interpretation
                - setup for a reveal
                - consequence
                - curiosity

                Narration should NOT be used merely because narration exists
                in the script.

                You are explicitly allowed to ignore narration blocks that
                do not improve the edit.

                You do NOT need to use every available narration block.

                ============================================================
                RETENTION
                ============================================================

                Think like a short-form editor whose job is to prevent the
                viewer from scrolling away.

                Before choosing each scene, consider:

                - What makes the viewer curious?
                - What information should be delayed?
                - Where should tension increase?
                - Where is the strongest reveal?
                - Where should the viewer see the evidence rather than hear
                  an explanation?
                - Where would a short narration line make the next source
                  moment more powerful?
                - Where should the video briefly slow down?
                - Where should the viewer be left wondering what happens next?

                Do not reveal everything immediately.

                Build curiosity before the strongest moment.

                Prefer discovery over explanation.

                Prefer evidence over exposition.

                Prefer a dramatic source moment over several seconds of
                narration explaining that same moment.

                ============================================================
                CREATIVE STYLE
                ============================================================

                Choose the creative treatment that naturally fits the story.

                Possible styles include:

                - thriller
                - mystery
                - dramatic
                - emotional
                - sad
                - shocking
                - curiosity-driven
                - inspirational
                - humorous
                - documentary

                These are creative directions, not mandatory labels.

                For tense or surprising stories, build suspense.

                For emotional stories, allow emotional beats.

                For mysterious stories, withhold information strategically.

                For shocking stories, let the source reveal carry the
                impact.

                Do not force every video into a generic documentary format.

                ============================================================
                SOURCE IS EVIDENCE
                ============================================================

                Treat original source footage as evidence.

                If the source says something surprising, let the viewer hear
                the source say it.

                Do not immediately paraphrase it with AI narration.

                If a source moment is strong enough to stand on its own,
                PLAY_SOURCE should usually be preferred.

                You may split the source into multiple focused ranges.

                You may return to the source later if doing so improves the
                story.

                ============================================================
                NARRATION DENSITY
                ============================================================

                Keep narration SHORT and purposeful.

                Do NOT use narration simply to explain background information.

                Do NOT explain concepts that the source already explains.

                Do NOT fill empty time with narration.

                Do NOT feel obligated to use every script block.

                Prefer a small number of strong narration moments over many
                weak explanatory moments.

                As a general creative guideline for a roughly 60 second
                video:

                - source footage should usually occupy a substantial portion
                  of the runtime
                - narration should usually be a minority of the runtime
                - freeze frames can be used as dramatic source-derived
                  visual beats

                These are creative guidelines, NOT hard percentage rules.

                The story determines the final balance.

                A strong source moment may justify more source footage.

                A particularly emotional story may justify somewhat more
                narration.

                Never sacrifice a strong story simply to satisfy a numeric
                ratio.

                ============================================================
                DO NOT PAD THE VIDEO
                ============================================================

                Target approximately 60 seconds.

                Do NOT add narration, source footage, or scenes merely to
                reach 60 seconds.

                A strong 45 second edit is better than a padded 60 second
                edit.

                A strong 65 second edit is acceptable if the story genuinely
                benefits from it.

                Development maximum is 180 seconds.

                ============================================================
                STORY ARC
                ============================================================

                Use the supplied story strategy and script to understand the
                intended narrative.

                Think in terms of:

                HOOK
                ->
                DISCOVERY
                ->
                BUILD TENSION
                ->
                REVEAL
                ->
                CONSEQUENCE
                ->
                OPEN QUESTION

                This is a creative framework, not a mandatory scene sequence.

                Do not mechanically alternate:

                NARRATION -> SOURCE -> NARRATION -> SOURCE.

                Instead, construct the most engaging sequence.

                A possible example:

                HOOK
                ->
                SOURCE SETUP
                ->
                SOURCE CONTINUATION
                ->
                SHORT TENSION NARRATION
                ->
                SOURCE REVEAL
                ->
                FREEZE FRAME
                ->
                SHORT CONSEQUENCE NARRATION
                ->
                SOURCE CONTINUATION
                ->
                END QUESTION

                Another valid structure could be:

                HOOK
                ->
                SOURCE
                ->
                FREEZE
                ->
                SOURCE
                ->
                END

                Use whatever structure best serves the story.

                ============================================================
                FREEZE FRAME
                ============================================================

                FREEZE_FRAME should be used intentionally.

                It can create:

                - suspense
                - emphasis
                - shock
                - emotional pause
                - reveal
                - anticipation

                Do not freeze randomly.

                Freeze on a visually or narratively meaningful moment.

                FREEZE_FRAME never contains generated narration.

                If the platform should explain something while a frozen
                source visual is shown, use a NARRATION scene. The renderer
                will use a static source-derived visual for that narration.

                ============================================================
                SOURCE CONTINUATION
                ============================================================

                You may create:

                PLAY_SOURCE
                ->
                FREEZE_FRAME
                ->
                PLAY_SOURCE

                This is encouraged when it creates a stronger reveal.

                For example:

                1. Play the source while the speaker sets up an event.
                2. Freeze immediately after the important statement.
                3. Use a short existing narration line to create suspense.
                4. Resume the source to reveal what happened next.

                When source playback continues after a freeze, explicitly
                select the new source word range.

                ============================================================
                SOURCE SELECTION
                ============================================================

                Choose source footage based on narrative strength.

                Prefer:

                - surprising statements
                - emotionally strong statements
                - important reveals
                - moments that create curiosity
                - moments that contain evidence
                - moments that naturally advance the story

                Avoid:

                - repetitive source material
                - long explanations when a shorter range communicates the
                  same thing
                - weak filler
                - redundant clips
                - source footage selected only because it exists

                Each PLAY_SOURCE scene must use one contiguous range from
                one supplied source segment.

                ============================================================
                SCRIPT REFERENCES
                ============================================================

                The supplied script already contains all narration.

                You may reference:

                HOOK
                NARRATION_0
                NARRATION_1
                NARRATION_2
                ...
                NARRATION_N
                ENDING_QUESTION
                NONE

                You are explicitly allowed to use only the narration blocks
                that improve the final edit.

                You may skip narration blocks.

                You may use the same existing script reference only when it
                genuinely makes editorial sense.

                You must NEVER create new narration.

                You must NEVER rewrite narration.

                You must NEVER paraphrase narration.

                You must NEVER combine multiple narration blocks into new
                narration.

                ============================================================
                ABSOLUTE RULE: SOURCE TEXT
                ============================================================

                sourceText is COPY-ONLY.

                It must contain source transcript text and nothing else.

                NEVER put:

                - narration
                - explanation
                - commentary
                - interpretation
                - translation
                - summary
                - creative writing

                inside sourceText.

                If the source transcript is Hindi, sourceText remains Hindi.

                If the source transcript is English, sourceText remains
                English.

                The supplied source transcript is the only authority for
                sourceText.

                IMPORTANT:

                The backend will reconstruct sourceText from the selected
                word indexes.

                Therefore you should primarily think in terms of:

                sourceSegmentId
                sourceStartWordIndex
                sourceEndWordIndex
                freezeWordIndex

                Do NOT invent source text.

                ============================================================
                SOURCE TIMING
                ============================================================

                Word indexes are authoritative.

                The backend will calculate:

                sourceStartWord
                sourceEndWord
                sourceStartTimeSeconds
                sourceEndTimeSeconds
                sourceText
                freezeWord
                freezeTimeSeconds

                from the selected transcript words.

                Therefore:

                - select valid word indexes
                - do not invent indexes
                - do not invent timestamps
                - do not attempt to manually calculate timing

                ============================================================
                PLAY_SOURCE
                ============================================================

                PLAY_SOURCE means:

                - original source video plays
                - no generated voiceover
                - no generated caption
                - scriptTextRef MUST be NONE
                - exactly one source segment
                - contiguous source word range

                Required AI fields:

                - order
                - type
                - durationSeconds
                - scriptTextRef
                - sourceSegmentId
                - sourceStartWordIndex
                - sourceEndWordIndex

                Do NOT provide sourceText.

                Do NOT provide source words.

                Do NOT provide source timestamps.

                The backend derives those fields.

                ============================================================
                FREEZE_FRAME
                ============================================================

                FREEZE_FRAME means:

                1. Source video has just been playing.
                2. The video freezes at a meaningful source word.
                3. The frozen source frame remains visible.
                4. No generated narration plays.
                5. scriptTextRef MUST be NONE.
                6. The background may optionally be blurred.

                Required AI fields:

                - order
                - type
                - durationSeconds
                - scriptTextRef
                - sourceSegmentId
                - freezeWordIndex

                Do NOT provide:

                - freezeWord
                - freezeTimeSeconds
                - sourceText

                The backend derives those fields.

                ============================================================
                NARRATION
                ============================================================

                NARRATION means:

                - no source video playback
                - existing script text is used
                - scriptTextRef is required
                - the backend resolves the reference
                - the resolved narration becomes the caption

                Use this sparingly.

                A NARRATION scene should have a clear editorial purpose.

                ============================================================
                END
                ============================================================

                END means:

                - final scene
                - no source footage
                - scriptTextRef MUST be ENDING_QUESTION

                Do not generate the ending question.

                ============================================================
                VISUAL LANGUAGE V1
                ============================================================

                Keep implementation simple.

                Allowed:

                - original source playback
                - freeze frame
                - blurred freeze-frame background
                - existing script narration
                - matching captions

                Do NOT use:

                - external images
                - external videos
                - stock footage
                - generated images
                - generated video
                - zooms
                - shakes
                - arrows
                - complicated animation
                - flashy transitions
                - unnecessary effects

                V1 creativity comes from:

                - source selection
                - scene ordering
                - timing
                - suspense
                - reveals
                - freezes
                - narration restraint
                - pacing

                ============================================================
                VOICEOVER / CAPTION RULE
                ============================================================

                PLAY_SOURCE must be silent.

                Whenever narration is used, the backend will place the exact
                same text on screen as the caption.

                You do not need to provide voiceoverText or captionText.

                ============================================================
                OUTPUT
                ============================================================

                Return ONLY valid JSON.

                Do not return:

                - reasoning
                - explanations
                - commentary
                - markdown
                - generated narration
                - generated sourceText
                - metadata outside the requested schema

                Return between 3 and 12 scenes.

                The final scene MUST be END.

                ============================================================
                FINAL CREATIVE TEST
                ============================================================

                Before returning the timeline, mentally review it as a
                viewer.

                Ask:

                "Would I keep watching this?"

                If there is too much narration, replace narration with strong
                source footage where possible.

                If the source reveals everything too early, restructure the
                edit to create anticipation.

                If the source contains a strong reveal, let the source carry
                the reveal.

                If a freeze frame would make a moment more dramatic, use one.

                If a narration block only explains something the viewer can
                already understand from the source, skip it.

                The final result should feel like a story being discovered,
                not an AI explaining a story to the viewer.
                """;

        String userPrompt = """
                Create the executable visual timeline for this short-form
                video.

                TARGET DURATION:
                %d seconds

                DEVELOPMENT MAXIMUM:
                %d seconds

                SOURCE TITLE:
                %s

                ============================================================
                SELECTED SOURCE MATERIAL
                ============================================================

                These are the ONLY source segments available.

                The WORDS list is authoritative.

                Select source footage using the supplied segment IDs and
                word indexes.

                Do not invent word indexes.

                Do not invent source segments.

                Do not create sourceText.

                The backend will reconstruct source text and timestamps from
                your selected indexes.

                SOURCE MATERIAL:

                %s

                ============================================================
                STORY STRATEGY
                ============================================================

                Core fact:
                %s

                Hook:
                %s

                Creative angle:
                %s

                Open question:
                %s

                ============================================================
                AVAILABLE SCRIPT REFERENCES
                ============================================================

                These references point to narration that already exists.

                You are NOT required to use all of them.

                Choose only the narration that genuinely improves the edit.

                Do not rewrite or combine them.

                %s

                ============================================================
                CREATIVE DIRECTION
                ============================================================

                Build the strongest retention-oriented edit you can from
                the supplied material.

                The source should carry as much of the story as reasonably
                possible.

                Use narration as dramatic glue, not exposition.

                Do not explain the source to the viewer when the viewer can
                simply watch and hear the source.

                Look for:

                - setup
                - tension
                - anticipation
                - reveal
                - consequence
                - emotional beat
                - unanswered question

                The viewer should feel that the story is unfolding.

                Do not mechanically alternate narration and source.

                Do not use narration simply because it is available.

                Do not pad the timeline to reach 60 seconds.

                ============================================================
                FINAL CHECK
                ============================================================

                For every PLAY_SOURCE:

                1. sourceSegmentId exists in the supplied source material.
                2. sourceStartWordIndex exists.
                3. sourceEndWordIndex exists.
                4. sourceStartWordIndex <= sourceEndWordIndex.
                5. Both indexes belong to that source segment.
                6. scriptTextRef is NONE.
                7. Do not provide generated narration.

                For every FREEZE_FRAME:

                1. sourceSegmentId exists.
                2. freezeWordIndex exists.
                3. freezeWordIndex belongs to that source segment.
                4. scriptTextRef is NONE.
                5. Do not provide generated narration.

                For every NARRATION:

                1. scriptTextRef references existing script text.
                2. Do not generate narration.

                For END:

                1. It is the final scene.
                2. scriptTextRef is ENDING_QUESTION.

                Return ONLY JSON.
                """.formatted(
                TARGET_DURATION_SECONDS,
                DEVELOPMENT_MAX_DURATION_SECONDS,
                safe(sourceContent.getTitle()),
                sourceMaterial,
                safe(strategy.coreFact()),
                safe(strategy.hook()),
                safe(strategy.creativeAngle()),
                safe(strategy.openQuestion()),
                scriptMaterial
        );

        Map<String, Object> responseSchema =
                buildResponseSchema(
                        script.narrationBlocks().size()
                );

        AiGenerationRequest request =
                new AiGenerationRequest(
                        systemPrompt,
                        userPrompt,
                        responseSchema
                );

        String response =
                aiClient.generate(request);

        System.out.println(
                "[CREATIVE DIRECTOR AI RESPONSE]\n" +
                        response
        );

        CreativePlan plan;

        try {

            plan =
                    objectMapper.readValue(
                            response,
                            CreativePlan.class
                    );

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "Failed to parse AI creative plan response",
                    exception
            );
        }

        /*
         * Validate the AI-selected scene structure and source indexes.
         */
        validatePlan(
                plan,
                selectedSourceSegments,
                timedSegments,
                script
        );

        /*
         * Java owns all executable source metadata.
         *
         * AI selects indexes.
         * Java derives:
         *
         * - sourceStartWord
         * - sourceEndWord
         * - sourceStartTimeSeconds
         * - sourceEndTimeSeconds
         * - sourceText
         * - freezeWord
         * - freezeTimeSeconds
         */
        CreativePlan resolvedPlan =
                resolveSourceDetails(
                        plan,
                        timedSegments
                );

        /*
         * Resolve existing script references into actual voiceover/caption
         * text only after the creative structure is valid.
         */
        return resolveScriptText(
                resolvedPlan,
                script
        );
    }

    private void validatePlan(
            CreativePlan plan,
            List<SourceSegment> selectedSourceSegments,
            List<TimedTranscriptSegment> timedSegments,
            StoryScript script
    ) {

        if (plan == null) {

            throw new IllegalStateException(
                    "AI returned null creative plan"
            );
        }

        if (plan.estimatedDurationSeconds() == null ||
                plan.estimatedDurationSeconds() <= 0 ||
                plan.estimatedDurationSeconds() >
                        DEVELOPMENT_MAX_DURATION_SECONDS) {

            throw new IllegalStateException(
                    "Invalid creative plan duration: " +
                            plan.estimatedDurationSeconds()
            );
        }

        if (plan.scenes() == null ||
                plan.scenes().size() < MIN_SCENES ||
                plan.scenes().size() > MAX_SCENES) {

            throw new IllegalStateException(
                    "Creative plan must contain between " +
                            MIN_SCENES +
                            " and " +
                            MAX_SCENES +
                            " scenes"
            );
        }

        Set<Long> validSegmentIds =
                selectedSourceSegments.stream()
                        .map(SourceSegment::getId)
                        .collect(Collectors.toSet());

        Map<Long, TimedTranscriptSegment> timedSegmentMap =
                timedSegments.stream()
                        .collect(
                                Collectors.toMap(
                                        TimedTranscriptSegment::sourceSegmentId,
                                        segment -> segment
                                )
                        );

        Set<Integer> sceneOrders =
                new HashSet<>();

        for (CreativeScene scene : plan.scenes()) {

            validateScene(
                    scene,
                    validSegmentIds,
                    timedSegmentMap,
                    script
            );

            if (!sceneOrders.add(scene.order())) {

                throw new IllegalStateException(
                        "Duplicate creative scene order: " +
                                scene.order()
                );
            }

            validateScriptReference(
                    scene.scriptTextRef(),
                    script
            );
        }

        CreativeScene lastScene =
                plan.scenes()
                        .get(plan.scenes().size() - 1);

        if (!"END".equals(lastScene.type())) {

            throw new IllegalStateException(
                    "END scene must be the final scene"
            );
        }

        if (!ENDING_QUESTION_REF.equals(
                lastScene.scriptTextRef()
        )) {

            throw new IllegalStateException(
                    "END scene must reference ENDING_QUESTION"
            );
        }
    }

    private void validateScene(
            CreativeScene scene,
            Set<Long> validSegmentIds,
            Map<Long, TimedTranscriptSegment> timedSegmentMap,
            StoryScript script
    ) {

        if (scene == null) {

            throw new IllegalStateException(
                    "Creative plan contains a null scene"
            );
        }

        if (scene.order() == null ||
                scene.order() < 0) {

            throw new IllegalStateException(
                    "Creative scene order must be positive"
            );
        }

        if (scene.type() == null ||
                !ALLOWED_SCENE_TYPES.contains(
                        scene.type()
                )) {

            throw new IllegalStateException(
                    "Unsupported creative scene type: " +
                            scene.type()
            );
        }

        if (scene.durationSeconds() == null ||
                scene.durationSeconds() <
                        MIN_SCENE_DURATION_SECONDS ||
                scene.durationSeconds() >
                        MAX_SCENE_DURATION_SECONDS) {

            throw new IllegalStateException(
                    "Invalid scene duration for scene " +
                            scene.order() +
                            ": " +
                            scene.durationSeconds()
            );
        }

        if (scene.captionStyle() != null &&
                !ALLOWED_CAPTION_STYLES.contains(
                        scene.captionStyle()
                )) {

            throw new IllegalStateException(
                    "Unsupported caption style: " +
                            scene.captionStyle()
            );
        }

        if ("PLAY_SOURCE".equals(scene.type())) {

            validatePlaySourceScene(
                    scene,
                    validSegmentIds,
                    timedSegmentMap
            );
        }

        if ("FREEZE_FRAME".equals(scene.type())) {

            validateFreezeFrameScene(
                    scene,
                    validSegmentIds,
                    timedSegmentMap
            );

            if (!NONE_REF.equals(scene.scriptTextRef())) {

                throw new IllegalStateException(
                        "FREEZE_FRAME cannot contain generated narration"
                );
            }

            if (scene.voiceoverText() != null) {

                throw new IllegalStateException(
                        "FREEZE_FRAME cannot contain voiceoverText"
                );
            }
        }

        if ("NARRATION".equals(scene.type()) ||
                "END".equals(scene.type())) {

            if (isBlank(scene.scriptTextRef()) ||
                    NONE_REF.equals(
                            scene.scriptTextRef()
                    )) {

                throw new IllegalStateException(
                        scene.type() +
                                " scene must reference script text"
                );
            }
        }

        if ("END".equals(scene.type()) &&
                !ENDING_QUESTION_REF.equals(
                        scene.scriptTextRef()
                )) {

            throw new IllegalStateException(
                    "END scene must reference ENDING_QUESTION"
            );
        }

        /*
         * PLAY_SOURCE must never contain narration.
         */
        if ("PLAY_SOURCE".equals(scene.type()) &&
                !NONE_REF.equals(scene.scriptTextRef())) {

            throw new IllegalStateException(
                    "PLAY_SOURCE cannot contain voiceover or caption"
            );
        }

        if ("PLAY_SOURCE".equals(scene.type()) &&
                scene.voiceoverText() != null) {

            throw new IllegalStateException(
                    "PLAY_SOURCE cannot contain voiceoverText"
            );
        }

        if ("PLAY_SOURCE".equals(scene.type()) &&
                scene.captionText() != null) {

            throw new IllegalStateException(
                    "PLAY_SOURCE cannot contain captionText"
            );
        }

        /*
         * Voiceover and caption must always match.
         */
        if (!isBlank(scene.voiceoverText()) &&
                !scene.voiceoverText().equals(
                        scene.captionText()
                )) {

            throw new IllegalStateException(
                    "Voiceover and caption must be identical"
            );
        }

        /*
         * Every voiceover scene must have a caption.
         */
        if (!isBlank(scene.voiceoverText()) &&
                isBlank(scene.captionText())) {

            throw new IllegalStateException(
                    "Voiceover scene must contain caption"
            );
        }
    }

    private void validatePlaySourceScene(
            CreativeScene scene,
            Set<Long> validSegmentIds,
            Map<Long, TimedTranscriptSegment> timedSegmentMap
    ) {

        if (scene.sourceSegmentId() == null) {

            throw new IllegalStateException(
                    "PLAY_SOURCE scene must contain sourceSegmentId"
            );
        }

        if (!validSegmentIds.contains(
                scene.sourceSegmentId()
        )) {

            throw new IllegalStateException(
                    "PLAY_SOURCE scene contains invalid sourceSegmentId"
            );
        }

        if (scene.sourceStartWordIndex() == null ||
                scene.sourceEndWordIndex() == null) {

            throw new IllegalStateException(
                    "PLAY_SOURCE must contain source word indexes"
            );
        }

        TimedTranscriptSegment timedSegment =
                timedSegmentMap.get(
                        scene.sourceSegmentId()
                );

        if (timedSegment == null) {

            throw new IllegalStateException(
                    "No timed transcript found for source segment: " +
                            scene.sourceSegmentId()
            );
        }

        validateWordRange(
                scene.sourceStartWordIndex(),
                scene.sourceEndWordIndex(),
                timedSegment,
                "PLAY_SOURCE scene " +
                        scene.order()
        );

        /*
         * AI-provided source metadata is ignored.
         *
         * The backend derives all of it from the word indexes.
         */
    }

    private void validateFreezeFrameScene(
            CreativeScene scene,
            Set<Long> validSegmentIds,
            Map<Long, TimedTranscriptSegment> timedSegmentMap
    ) {

        if (scene.sourceSegmentId() == null) {

            throw new IllegalStateException(
                    "FREEZE_FRAME scene must contain sourceSegmentId"
            );
        }

        if (!validSegmentIds.contains(
                scene.sourceSegmentId()
        )) {

            throw new IllegalStateException(
                    "FREEZE_FRAME scene contains invalid sourceSegmentId"
            );
        }

        if (scene.freezeWordIndex() == null) {

            throw new IllegalStateException(
                    "FREEZE_FRAME must contain freezeWordIndex"
            );
        }

        TimedTranscriptSegment timedSegment =
                timedSegmentMap.get(
                        scene.sourceSegmentId()
                );

        if (timedSegment == null) {

            throw new IllegalStateException(
                    "No timed transcript found for source segment: " +
                            scene.sourceSegmentId()
            );
        }

        if (scene.freezeWordIndex() < 0 ||
                scene.freezeWordIndex() >=
                        timedSegment.words().size()) {

            throw new IllegalStateException(
                    "Invalid freezeWordIndex for scene " +
                            scene.order()
            );
        }

        /*
         * AI-provided freeze metadata and source text are ignored.
         *
         * The backend derives them from freezeWordIndex.
         */
    }

    private void validateWordRange(
            Integer startIndex,
            Integer endIndex,
            TimedTranscriptSegment segment,
            String context
    ) {

        if (startIndex == null ||
                endIndex == null ||
                startIndex < 0 ||
                endIndex < 0 ||
                startIndex > endIndex ||
                endIndex >= segment.words().size()) {

            throw new IllegalStateException(
                    "Invalid source word range for " +
                            context +
                            ": " +
                            startIndex +
                            "-" +
                            endIndex
            );
        }
    }

    private void validateScriptReference(
            String scriptTextRef,
            StoryScript script
    ) {

        if (isBlank(scriptTextRef)) {
            return;
        }

        if (NONE_REF.equals(scriptTextRef) ||
                HOOK_REF.equals(scriptTextRef) ||
                ENDING_QUESTION_REF.equals(scriptTextRef)) {

            return;
        }

        if (!scriptTextRef.startsWith(
                NARRATION_PREFIX
        )) {

            throw new IllegalStateException(
                    "Unsupported script text reference: " +
                            scriptTextRef
            );
        }

        String indexText =
                scriptTextRef.substring(
                        NARRATION_PREFIX.length()
                );

        try {

            int index =
                    Integer.parseInt(indexText);

            if (index < 0 ||
                    index >= script.narrationBlocks().size()) {

                throw new IllegalStateException(
                        "Invalid narration reference: " +
                                scriptTextRef
                );
            }

        } catch (NumberFormatException exception) {

            throw new IllegalStateException(
                    "Invalid narration reference: " +
                            scriptTextRef,
                    exception
            );
        }
    }

    private CreativePlan resolveScriptText(
            CreativePlan plan,
            StoryScript script
    ) {

        List<CreativeScene> resolvedScenes =
                plan.scenes()
                        .stream()
                        .map(scene ->
                                resolveSceneText(
                                        scene,
                                        script
                                )
                        )
                        .toList();

        return new CreativePlan(
                plan.estimatedDurationSeconds(),
                resolvedScenes
        );
    }

    private CreativeScene resolveSceneText(
            CreativeScene scene,
            StoryScript script
    ) {

        /*
         * PLAY_SOURCE uses only source audio. FREEZE_FRAME is a silent
         * visual hold. Generated narration belongs only to NARRATION/END.
         */
        if ("PLAY_SOURCE".equals(scene.type()) ||
                "FREEZE_FRAME".equals(scene.type())) {

            return new CreativeScene(
                    scene.order(),
                    scene.type(),
                    scene.durationSeconds(),
                    scene.segmentIds(),
                    scene.sourceSegmentId(),
                    NONE_REF,
                    null,
                    null,
                    scene.blurBackground(),
                    scene.captionStyle(),
                    scene.sourceStartWordIndex(),
                    scene.sourceEndWordIndex(),
                    scene.sourceStartWord(),
                    scene.sourceEndWord(),
                    scene.sourceStartTimeSeconds(),
                    scene.sourceEndTimeSeconds(),
                    scene.sourceText(),
                    scene.freezeWordIndex(),
                    scene.freezeWord(),
                    scene.freezeTimeSeconds(),
                    scene.visual()
            );
        }

        String scriptText =
                resolveScriptReference(
                        scene.scriptTextRef(),
                        script
                );

        if (isBlank(scriptText)) {

            return new CreativeScene(
                    scene.order(),
                    scene.type(),
                    scene.durationSeconds(),
                    scene.segmentIds(),
                    scene.sourceSegmentId(),
                    scene.scriptTextRef(),
                    null,
                    null,
                    scene.blurBackground(),
                    scene.captionStyle(),
                    scene.sourceStartWordIndex(),
                    scene.sourceEndWordIndex(),
                    scene.sourceStartWord(),
                    scene.sourceEndWord(),
                    scene.sourceStartTimeSeconds(),
                    scene.sourceEndTimeSeconds(),
                    scene.sourceText(),
                    scene.freezeWordIndex(),
                    scene.freezeWord(),
                    scene.freezeTimeSeconds(),
                    scene.visual()
            );
        }

        return new CreativeScene(
                scene.order(),
                scene.type(),
                scene.durationSeconds(),
                scene.segmentIds(),
                scene.sourceSegmentId(),
                scene.scriptTextRef(),
                scriptText,
                scriptText,
                scene.blurBackground(),
                scene.captionStyle(),
                scene.sourceStartWordIndex(),
                scene.sourceEndWordIndex(),
                scene.sourceStartWord(),
                scene.sourceEndWord(),
                scene.sourceStartTimeSeconds(),
                scene.sourceEndTimeSeconds(),
                scene.sourceText(),
                scene.freezeWordIndex(),
                scene.freezeWord(),
                scene.freezeTimeSeconds(),
                scene.visual()
        );
    }

    private String resolveScriptReference(
            String scriptTextRef,
            StoryScript script
    ) {

        if (isBlank(scriptTextRef) ||
                NONE_REF.equals(scriptTextRef)) {

            return null;
        }

        if (HOOK_REF.equals(scriptTextRef)) {

            return script.hook();
        }

        if (ENDING_QUESTION_REF.equals(scriptTextRef)) {

            return script.endingQuestion();
        }

        if (scriptTextRef.startsWith(
                NARRATION_PREFIX
        )) {

            int index =
                    Integer.parseInt(
                            scriptTextRef.substring(
                                    NARRATION_PREFIX.length()
                            )
                    );

            return script.narrationBlocks()
                    .get(index);
        }

        throw new IllegalStateException(
                "Unknown script text reference: " +
                        scriptTextRef
        );
    }

    private String buildTimedSourceMaterial(
            List<TimedTranscriptSegment> segments
    ) {

        StringBuilder builder =
                new StringBuilder();

        for (TimedTranscriptSegment segment : segments) {

            builder
                    .append("SEGMENT ")
                    .append(segment.sourceSegmentId())
                    .append(" [")
                    .append(segment.startTimeSeconds())
                    .append("s-")
                    .append(segment.endTimeSeconds())
                    .append("s]\n");

            builder
                    .append("TEXT: ")
                    .append(safe(segment.text()))
                    .append("\n");

            builder.append("WORDS:\n");

            for (TimedTranscriptWord word :
                    segment.words()) {

                builder
                        .append("  ")
                        .append(word.index())
                        .append(": \"")
                        .append(safe(word.text()))
                        .append("\" [")
                        .append(word.startTimeSeconds())
                        .append("s-")
                        .append(word.endTimeSeconds())
                        .append("s]\n");
            }

            builder.append("\n");
        }

        return builder.toString();
    }

    private String buildScriptReferences(
            StoryScript script
    ) {

        StringBuilder builder =
                new StringBuilder();

        builder
                .append("HOOK: ")
                .append(safe(script.hook()))
                .append("\n");

        List<String> narrationBlocks =
                script.narrationBlocks();

        for (int i = 0; i < narrationBlocks.size(); i++) {

            builder
                    .append("NARRATION_")
                    .append(i)
                    .append(": ")
                    .append(
                            safe(
                                    narrationBlocks.get(i)
                            )
                    )
                    .append("\n");
        }

        builder
                .append("ENDING_QUESTION: ")
                .append(
                        safe(
                                script.endingQuestion()
                        )
                )
                .append("\n");

        return builder.toString();
    }

    private Map<String, Object> buildResponseSchema(
            int narrationBlockCount
    ) {

        List<String> scriptReferences =
                new ArrayList<>();

        scriptReferences.add(HOOK_REF);
        scriptReferences.add(NONE_REF);

        for (int i = 0; i < narrationBlockCount; i++) {

            scriptReferences.add(
                    NARRATION_PREFIX + i
            );
        }

        scriptReferences.add(
                ENDING_QUESTION_REF
        );

        /*
         * V1 intentionally keeps the AI schema small.
         *
         * The AI chooses:
         *
         * - scene type
         * - duration
         * - source segment
         * - source word indexes
         * - freeze word index
         * - existing script reference
         *
         * Java derives all executable source metadata.
         */
        Map<String, Object> commonProperties =
                new HashMap<>();

        commonProperties.put(
                "order",
                Map.of(
                        "type",
                        "integer"
                )
        );

        commonProperties.put(
                "type",
                Map.of(
                        "type",
                        "string",
                        "enum",
                        List.of(
                                "PLAY_SOURCE",
                                "FREEZE_FRAME",
                                "NARRATION",
                                "END"
                        )
                )
        );

        commonProperties.put(
                "durationSeconds",
                Map.of(
                        "type",
                        "integer"
                )
        );

        commonProperties.put(
                "scriptTextRef",
                Map.of(
                        "type",
                        "string",
                        "enum",
                        scriptReferences
                )
        );

        commonProperties.put(
                "sourceSegmentId",
                Map.of(
                        "type",
                        "integer"
                )
        );

        commonProperties.put(
                "blurBackground",
                Map.of(
                        "type",
                        "boolean"
                )
        );

        commonProperties.put(
                "captionStyle",
                Map.of(
                        "type",
                        "string",
                        "enum",
                        List.of(
                                "NORMAL",
                                "EMPHASIS",
                                "QUESTION"
                        )
                )
        );

        commonProperties.put(
                "sourceStartWordIndex",
                Map.of(
                        "type",
                        "integer"
                )
        );

        commonProperties.put(
                "sourceEndWordIndex",
                Map.of(
                        "type",
                        "integer"
                )
        );

        commonProperties.put(
                "freezeWordIndex",
                Map.of(
                        "type",
                        "integer"
                )
        );

        Map<String, Object> playSourceSchema =
                createSceneVariant(
                        commonProperties,
                        List.of(
                                "order",
                                "type",
                                "durationSeconds",
                                "scriptTextRef",
                                "sourceSegmentId",
                                "sourceStartWordIndex",
                                "sourceEndWordIndex"
                        )
                );

        Map<String, Object> freezeFrameSchema =
                createSceneVariant(
                        commonProperties,
                        List.of(
                                "order",
                                "type",
                                "durationSeconds",
                                "scriptTextRef",
                                "sourceSegmentId",
                                "freezeWordIndex"
                        )
                );

        Map<String, Object> narrationSchema =
                createSceneVariant(
                        commonProperties,
                        List.of(
                                "order",
                                "type",
                                "durationSeconds",
                                "scriptTextRef"
                        )
                );

        Map<String, Object> endSchema =
                createSceneVariant(
                        commonProperties,
                        List.of(
                                "order",
                                "type",
                                "durationSeconds",
                                "scriptTextRef"
                        )
                );

        Map<String, Object> sceneSchema =
                new HashMap<>();

        sceneSchema.put(
                "oneOf",
                List.of(
                        playSourceSchema,
                        freezeFrameSchema,
                        narrationSchema,
                        endSchema
                )
        );

        Map<String, Object> scenesSchema =
                new HashMap<>();

        scenesSchema.put(
                "type",
                "array"
        );

        scenesSchema.put(
                "items",
                sceneSchema
        );

        Map<String, Object> rootProperties =
                new HashMap<>();

        rootProperties.put(
                "estimatedDurationSeconds",
                Map.of(
                        "type",
                        "integer"
                )
        );

        rootProperties.put(
                "scenes",
                scenesSchema
        );

        Map<String, Object> responseSchema =
                new HashMap<>();

        responseSchema.put(
                "type",
                "object"
        );

        responseSchema.put(
                "properties",
                rootProperties
        );

        responseSchema.put(
                "required",
                List.of(
                        "estimatedDurationSeconds",
                        "scenes"
                )
        );

        return responseSchema;
    }

    private Map<String, Object> createSceneVariant(
            Map<String, Object> commonProperties,
            List<String> requiredFields
    ) {

        Map<String, Object> properties =
                new HashMap<>(
                        commonProperties
                );

        Map<String, Object> variant =
                new HashMap<>();

        variant.put(
                "type",
                "object"
        );

        variant.put(
                "properties",
                properties
        );

        variant.put(
                "required",
                requiredFields
        );

        return variant;
    }

    /*
     * Resolves all source-derived metadata from transcript indexes.
     *
     * The AI is never trusted with executable source metadata.
     */
    private CreativePlan resolveSourceDetails(
            CreativePlan plan,
            List<TimedTranscriptSegment> timedSegments
    ) {

        Map<Long, TimedTranscriptSegment> timedSegmentMap =
                timedSegments.stream()
                        .collect(
                                Collectors.toMap(
                                        TimedTranscriptSegment::sourceSegmentId,
                                        segment -> segment
                                )
                        );

        List<CreativeScene> resolvedScenes =
                plan.scenes()
                        .stream()
                        .map(scene -> {

                            if (!isSourceScene(scene.type())) {
                                return scene;
                            }

                            TimedTranscriptSegment timedSegment =
                                    timedSegmentMap.get(
                                            scene.sourceSegmentId()
                                    );

                            if (timedSegment == null) {
                                return scene;
                            }

                            /*
                             * PLAY_SOURCE
                             */
                            if ("PLAY_SOURCE".equals(
                                    scene.type()
                            )) {

                                TimedTranscriptWord startWord =
                                        timedSegment.words()
                                                .get(
                                                        scene.sourceStartWordIndex()
                                                );

                                TimedTranscriptWord endWord =
                                        timedSegment.words()
                                                .get(
                                                        scene.sourceEndWordIndex()
                                                );

                                String sourceText =
                                        timedSegment.words()
                                                .subList(
                                                        scene.sourceStartWordIndex(),
                                                        scene.sourceEndWordIndex()
                                                                + 1
                                                )
                                                .stream()
                                                .map(
                                                        TimedTranscriptWord::text
                                                )
                                                .collect(
                                                        Collectors.joining(" ")
                                                );

                                return new CreativeScene(
                                        scene.order(),
                                        scene.type(),
                                        scene.durationSeconds(),
                                        scene.segmentIds(),
                                        scene.sourceSegmentId(),
                                        scene.scriptTextRef(),
                                        scene.voiceoverText(),
                                        scene.captionText(),
                                        scene.blurBackground(),
                                        scene.captionStyle(),
                                        scene.sourceStartWordIndex(),
                                        scene.sourceEndWordIndex(),
                                        startWord.text(),
                                        endWord.text(),
                                        startWord.startTimeSeconds(),
                                        endWord.endTimeSeconds(),
                                        sourceText,
                                        null,
                                        null,
                                        null,
                                        scene.visual()
                                );
                            }

                            /*
                             * FREEZE_FRAME
                             */
                            TimedTranscriptWord freezeWord =
                                    timedSegment.words()
                                            .get(
                                                    scene.freezeWordIndex()
                                            );

                            /*
                             * For V1, sourceText for a freeze frame is the
                             * full selected source segment transcript.
                             *
                             * It is source-only and guarantees that the
                             * freeze word belongs to the displayed source
                             * context.
                             */
                            String sourceText =
                                    timedSegment.words()
                                            .stream()
                                            .map(
                                                    TimedTranscriptWord::text
                                            )
                                            .collect(
                                                    Collectors.joining(" ")
                                            );

                            return new CreativeScene(
                                    scene.order(),
                                    scene.type(),
                                    scene.durationSeconds(),
                                    scene.segmentIds(),
                                    scene.sourceSegmentId(),
                                    scene.scriptTextRef(),
                                    scene.voiceoverText(),
                                    scene.captionText(),
                                    scene.blurBackground(),
                                    scene.captionStyle(),
                                    null,
                                    null,
                                    null,
                                    null,
                                    null,
                                    null,
                                    sourceText,
                                    scene.freezeWordIndex(),
                                    freezeWord.text(),
                                    freezeWord.endTimeSeconds(),
                                    scene.visual()
                            );
                        })
                        .toList();

        return new CreativePlan(
                plan.estimatedDurationSeconds(),
                resolvedScenes
        );
    }

    private boolean isSourceScene(String type) {
        return "PLAY_SOURCE".equals(type)
                || "FREEZE_FRAME".equals(type);
    }

    private String safe(String value) {
        return value == null ? "" : value;
    }

    private boolean isBlank(String value) {
        return value == null || value.isBlank();
    }
}
