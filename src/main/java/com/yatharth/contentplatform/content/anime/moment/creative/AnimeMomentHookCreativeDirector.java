package com.yatharth.contentplatform.content.anime.moment.creative;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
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
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

@Component
@RequiredArgsConstructor
public class AnimeMomentHookCreativeDirector {

    private static final Set<String> ALLOWED_TYPES = Set.of(
            "PLAY_SOURCE", "NARRATION_OVER_SOURCE", "NARRATION", "END"
    );

    private static final Set<String> ALLOWED_FRAMINGS = Set.of(
            "FIT_BLUR", "PORTRAIT_CENTER", "COVER_CROP"
    );

    /**
     * Must stay aligned with the anime render request. Source anime remains 1.0x;
     * only generated narration is accelerated.
     */
    private static final double NARRATION_PLAYBACK_RATE = 1.5;

    /**
     * Conservative planning estimate for Kokoro/local narration before playback
     * acceleration. 2.5 words/second is roughly 150 WPM. The worker still
     * measures the real generated audio and remains the final safety net.
     */
    private static final double NATURAL_NARRATION_WORDS_PER_SECOND = 2.5;

    /**
     * Small buffer for punctuation, TTS cadence, and estimation error.
     */
    private static final double NARRATION_FIT_SAFETY_SECONDS = 0.75;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;
    private final AnimeSourceWindowBuilder sourceWindowBuilder;

    public CreativePlan direct(SourceContent sourceContent,
                               List<SourceSegment> selectedCandidateSegments,
                               MomentStoryStrategy strategy,
                               AnimeMomentHookScript script) {
        if (sourceContent == null || strategy == null || script == null) {
            throw new IllegalArgumentException("Anime creative input is required");
        }

        List<AnimeSourceWindow> windows = sourceWindowBuilder.build(selectedCandidateSegments);
        String basePrompt = userPrompt(sourceContent, strategy, script, windows);
        Exception lastFailure = null;

        for (int attempt = 1; attempt <= 3; attempt++) {
            String correction = lastFailure == null ? "" : """

                    ============================================================
                    PREVIOUS PLAN REJECTED
                    ============================================================
                    %s

                    Regenerate the edit plan and correct this exact violation.
                    """.formatted(lastFailure.getMessage());
            String response = aiClient.generate(new AiGenerationRequest(
                    systemPrompt(), basePrompt + correction, responseSchema(script)));
            try {
                AnimeMomentHookCreativePlan plan = objectMapper.readValue(
                        response, AnimeMomentHookCreativePlan.class);
                return validateAndConvert(plan, windows, script);
            } catch (Exception exception) {
                lastFailure = exception;
            }
        }

        throw new IllegalStateException(
                "AI could not produce an acceptable anime Moment Hook creative plan",
                lastFailure);
    }

    private String systemPrompt() {
        return """
                You are the anime-only creative director for a MOMENT_HOOK Short.

                The moving anime footage is the star. Build a complete mini-arc:
                open loop -> pressure/context -> decisive moment -> reaction/consequence
                -> anime-specific interpretation or payoff.

                The supplied timeline contains DIALOGUE_RUN windows and VISUAL_GAP
                windows. VISUAL_GAP means real episode footage with no subtitles; it
                may contain the attack, transformation, reaction, impact, reveal or
                dramatic pause. Never treat missing subtitles as missing video.

                Allowed scene types:
                PLAY_SOURCE: moving anime at 1.0x with original source audio.
                NARRATION_OVER_SOURCE: moving anime at 1.0x, source audio muted,
                generated narration at about 1.5x, synced generated captions.
                NARRATION: generated narration over one intentional static source
                frame; use only when a hold is creatively stronger than movement.
                END: final generated engagement close.

                Prefer coherent source runs, including adjacent DIALOGUE_RUN and
                VISUAL_GAP windows, rather than chopping the exchange into tiny clips.
                Preserve attacks and the reactions/consequences that make them land.
                Do not put narration over important dubbed dialogue. Use
                NARRATION_OVER_SOURCE primarily on action-only or visually useful
                footage when the narration adds anticipation, interpretation, theory,
                character meaning, power implication, or connective clarity.

                Creative audio-preservation guidance:
                - Prefer NARRATION_OVER_SOURCE on VISUAL_GAP footage. Avoid covering important dubbed dialogue when the original audio matters.
                - Prefer PLAY_SOURCE when source dialogue, action, impact sounds, or music are important to the moment.
                - PLAY_SOURCE always uses scriptTextRef NONE.
                - Infer important subtitle-free footage from its surrounding
                  dialogue, the supplied story beats, core fact, creative angle,
                  retention treatment, and visual-window position. Gap length alone
                  does not determine importance.
                - If a VISUAL_GAP plausibly contains the decisive attack,
                  transformation, impact, reaction, power-up, reveal, music drop,
                  scream, or sound-dependent payoff described by the story, preserve
                  it with PLAY_SOURCE and original audio.
                - When a VISUAL_GAP lies between setup dialogue and an immediate
                  reaction/consequence, treat that causal placement as strong
                  evidence that the gap may contain decisive action.
                - Preserve meaningful subtitle-free action, impact, reaction, or
                  music-dependent payoff with PLAY_SOURCE and original audio.
                - NARRATION_OVER_SOURCE is appropriate only when you are confident
                  muting the original audio does not weaken the anime moment.
                - Every generated narration reference has a minimum rendered-time
                  estimate in SCRIPT REFERENCES. For NARRATION_OVER_SOURCE, the
                  selected moving source range must be at least that long. Never
                  squeeze a long narration line into a shorter visual window.
                - If a narration line cannot safely fit a useful VISUAL_GAP, choose
                  a longer safe VISUAL_GAP or use ordinary NARRATION on an
                  intentional static frame instead. Never rely on looping footage.
                - Preserve the complete final DIALOGUE_RUN with PLAY_SOURCE so the
                  reaction, consequence, or power explanation is not clipped.

                Never invent or rewrite narration. scriptTextRef must be HOOK,
                NARRATION_0..N, ENGAGEMENT_CLOSE, or NONE. voiceoverText and
                captionText must exactly equal the referenced supplied text.

                Every moving scene must use exact timestamps inside the supplied
                windows. It may join adjacent windows into one continuous range.
                PLAY_SOURCE must not contain generated voiceover or captions.

                FRAMING:
                Every scene must choose one framing value:
                - FIT_BLUR: preserve the full 16:9 frame over a blurred 9:16 background.
                  Use for wide battles, two-character compositions, transformations,
                  attacks crossing the frame, or any shot where cropping may lose
                  important visual information.
                - PORTRAIT_CENTER: use a safer centered 3:4 portrait crop inside the
                  9:16 canvas. Prefer for a clearly centered single character, close-up,
                  medium reaction, or dialogue-focused shot where the focal subject is
                  expected near center. This is the default portrait treatment.
                - COVER_CROP: full 9:16 center crop. Use rarely, only for an obvious
                  centered close-up where aggressive cropping is safe.
                Do not guess left/right subject positions. Advanced subject tracking,
                reaction reframes, and horizontal pans are handled in a later phase.

                Do not pad to a duration target and do not omit strong subtitle-free
                footage merely to make the edit shorter. Return only JSON.
                """;
    }

    private String userPrompt(SourceContent sourceContent,
                              MomentStoryStrategy strategy,
                              AnimeMomentHookScript script,
                              List<AnimeSourceWindow> windows) {
        return """
                Build the executable anime Moment Hook edit plan.

                TITLE: %s
                RETENTION STYLE: %s
                ENDING STYLE: %s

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

                SCRIPT REFERENCES:
                %s

                SOURCE WINDOWS:
                %s

                Requirements:
                - Preserve useful subtitle-free action/reaction windows.
                - Source footage is always 1.0x.
                - Generated narration is later rendered at about 1.5x.
                - Respect the minimum rendered-time estimate shown beside every
                  narration reference. durationSeconds must be at least that value.
                - For NARRATION_OVER_SOURCE, sourceEndTimeSeconds -
                  sourceStartTimeSeconds must also be at least that value.
                - Before choosing NARRATION_OVER_SOURCE, compare that window with
                  the supplied story beats and surrounding dialogue. If it may contain
                  the decisive action/reaction/payoff, use PLAY_SOURCE instead.
                - Use NARRATION_OVER_SOURCE only when muting source audio will not
                  destroy meaningful dialogue, attack/impact audio, music, reactions,
                  or sound-dependent payoff.
                - If unsure, preserve the original anime audio with PLAY_SOURCE.
                - sourceWindowIds must name every window covered by a moving range.
                - Choose framing per scene. Prefer PORTRAIT_CENTER for centered
                  character/reaction/dialogue moments; choose FIT_BLUR when the source
                  range is likely wide, action-heavy, multi-character, or composition
                  sensitive. Use COVER_CROP only when an aggressive centered crop is
                  clearly safe.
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
                buildScript(script),
                buildWindows(windows));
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
        appendScriptReference(result, "HOOK", script.hook());
        for (int index = 0; index < script.narrationBlocks().size(); index++) {
            appendScriptReference(
                    result,
                    "NARRATION_" + index,
                    script.narrationBlocks().get(index)
            );
        }
        appendScriptReference(result, "ENGAGEMENT_CLOSE", script.engagementClose());
        return result.toString();
    }

    private void appendScriptReference(StringBuilder result, String ref, String text) {
        result.append(ref)
                .append(" [minimum rendered seconds: ")
                .append(minimumPlannedNarrationSeconds(text))
                .append("]: ")
                .append(text)
                .append('\n');
    }

    private String buildWindows(List<AnimeSourceWindow> windows) {
        StringBuilder result = new StringBuilder();
        for (AnimeSourceWindow window : windows) {
            result.append(window.id()).append(' ').append(window.type()).append(' ')
                    .append(format(window.startTimeSeconds())).append('-')
                    .append(format(window.endTimeSeconds())).append("\n")
                    .append(window.transcript()).append("\n");
            if ("VISUAL_GAP".equals(window.type())) {
                result.append("Previous dialogue: ").append(window.previousDialogue()).append("\n")
                        .append("Next dialogue: ").append(window.nextDialogue()).append("\n");
            }
            result.append('\n');
        }
        return result.toString();
    }

    CreativePlan validateAndConvert(AnimeMomentHookCreativePlan plan,
                                    List<AnimeSourceWindow> windows,
                                    AnimeMomentHookScript script) {
        if (plan == null || plan.scenes() == null || plan.scenes().isEmpty()) {
            throw new IllegalStateException("Anime creative plan must contain scenes");
        }
        if (plan.estimatedDurationSeconds() == null
                || plan.estimatedDurationSeconds() <= 0) {
            throw new IllegalStateException("Anime creative plan duration must be positive");
        }
        if (plan.estimatedDurationSeconds()
                > AnimeShortMode.MOMENT_HOOK.maximumDurationSeconds()) {
            throw new IllegalStateException(
                    "Anime creative plan exceeds "
                            + AnimeShortMode.MOMENT_HOOK.maximumDurationSeconds()
                            + " seconds");
        }
        if (plan.scenes().size() > AnimeShortMode.MOMENT_HOOK.maximumScenes()) {
            throw new IllegalStateException(
                    "Anime creative plan exceeds "
                            + AnimeShortMode.MOMENT_HOOK.maximumScenes()
                            + " scenes");
        }

        Map<String, AnimeSourceWindow> byId = windows.stream().collect(
                Collectors.toMap(AnimeSourceWindow::id, Function.identity()));
        Map<String, String> scriptRefs = scriptReferences(script);
        List<CreativeScene> converted = new ArrayList<>();
        Set<Integer> sceneOrders = new LinkedHashSet<>();
        int previousOrder = Integer.MIN_VALUE;
        int endCount = 0;

        for (int index = 0; index < plan.scenes().size(); index++) {
            AnimeMomentHookCreativeScene scene = plan.scenes().get(index);
            if (scene == null || !ALLOWED_TYPES.contains(scene.type())) {
                throw new IllegalStateException("Unsupported anime creative scene type");
            }
            if (scene.order() == null || scene.order() < 0) {
                throw new IllegalStateException("Anime creative scene order must be non-negative");
            }
            if (!sceneOrders.add(scene.order())) {
                throw new IllegalStateException(
                        "Duplicate anime creative scene order: " + scene.order());
            }
            if (scene.order() <= previousOrder) {
                throw new IllegalStateException(
                        "Anime creative scene orders must be strictly ascending");
            }
            previousOrder = scene.order();

            if (scene.durationSeconds() == null || scene.durationSeconds() <= 0) {
                throw new IllegalStateException(
                        "Anime creative scene duration must be positive");
            }

            boolean moving = "PLAY_SOURCE".equals(scene.type())
                    || "NARRATION_OVER_SOURCE".equals(scene.type());
            if (moving) {
                validateMovingScene(scene, byId);
            }

            String ref = value(scene.scriptTextRef()).isBlank() ? "NONE" : scene.scriptTextRef();
            if (!scriptRefs.containsKey(ref)) {
                throw new IllegalStateException("Unknown anime script reference: " + ref);
            }
            String expectedText = scriptRefs.get(ref);

            String effectiveType = scene.type();
            int effectiveDurationSeconds = scene.durationSeconds();
            Double effectiveSourceStart = scene.sourceStartTimeSeconds();
            Double effectiveSourceEnd = scene.sourceEndTimeSeconds();

            if (!"PLAY_SOURCE".equals(scene.type())) {
                int minimumNarrationSeconds = minimumPlannedNarrationSeconds(expectedText);
                effectiveDurationSeconds = Math.max(
                        effectiveDurationSeconds,
                        minimumNarrationSeconds
                );

                if ("NARRATION_OVER_SOURCE".equals(scene.type())) {
                    double availableSeconds =
                            scene.sourceEndTimeSeconds() - scene.sourceStartTimeSeconds();

                    if (availableSeconds + 0.01 < minimumNarrationSeconds) {
                        // Deterministic safety fallback. The AI chose moving footage
                        // that is too short for the final 1.5x narration. Never loop
                        // or speed up the anime to compensate. Freeze the first frame
                        // of that chosen visual range and render ordinary NARRATION.
                        effectiveType = "NARRATION";
                        effectiveSourceEnd = effectiveSourceStart;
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
                    throw new IllegalStateException("PLAY_SOURCE must use scriptTextRef NONE");
                }
                if (!value(scene.voiceoverText()).isBlank() || !value(scene.captionText()).isBlank()) {
                    throw new IllegalStateException("PLAY_SOURCE cannot contain generated narration");
                }
            } else if (("NARRATION".equals(scene.type())
                    || "NARRATION_OVER_SOURCE".equals(scene.type())
                    || "END".equals(scene.type())) && "NONE".equals(ref)) {
                throw new IllegalStateException(scene.type() + " requires an existing script reference");
            }

            if ("END".equals(scene.type())) {
                endCount++;
                if (!"ENGAGEMENT_CLOSE".equals(ref)) {
                    throw new IllegalStateException(
                            "END must reference ENGAGEMENT_CLOSE");
                }
                if (index != plan.scenes().size() - 1) {
                    throw new IllegalStateException("END must be the final anime creative scene");
                }
            }

            String voiceoverText = "PLAY_SOURCE".equals(effectiveType) ? null : expectedText;
            String captionText = "PLAY_SOURCE".equals(effectiveType) ? null : expectedText;

            List<Long> segmentIds = resolveSegmentIds(scene.sourceWindowIds(), byId);
            CreativeFramingMode framing = resolveFraming(scene, byId);
            CreativeVisual visual = new CreativeVisual(
                    CreativeVisualType.VIDEO,
                    null,
                    framing,
                    CreativeImageMotion.STATIC
            );
            converted.add(new CreativeScene(
                    scene.order(), effectiveType, effectiveDurationSeconds, segmentIds,
                    segmentIds.isEmpty() ? null : segmentIds.get(0), ref,
                    voiceoverText, captionText, false,
                    "ENGAGEMENT_CLOSE".equals(ref) ? "QUESTION" : "NORMAL",
                    null, null, null, null,
                    effectiveSourceStart, effectiveSourceEnd,
                    null, null, null,
                    "NARRATION".equals(effectiveType) ? effectiveSourceStart : null,
                    visual
            ));
        }

        if (endCount != 1) {
            throw new IllegalStateException(
                    "Anime creative plan must contain exactly one END scene");
        }

        return new CreativePlan(plan.estimatedDurationSeconds(), List.copyOf(converted));
    }

    private CreativeFramingMode resolveFraming(
            AnimeMomentHookCreativeScene scene,
            Map<String, AnimeSourceWindow> byId
    ) {
        String requested = value(scene.framing()).toUpperCase();
        if (!requested.isBlank()) {
            if (!ALLOWED_FRAMINGS.contains(requested)) {
                throw new IllegalStateException(
                        "Unsupported anime framing: " + requested
                );
            }
            return CreativeFramingMode.valueOf(requested);
        }

        if ("NARRATION".equals(scene.type()) || "END".equals(scene.type())) {
            return CreativeFramingMode.PORTRAIT_CENTER;
        }

        double sourceDuration = scene.sourceStartTimeSeconds() != null
                && scene.sourceEndTimeSeconds() != null
                ? scene.sourceEndTimeSeconds() - scene.sourceStartTimeSeconds()
                : 0.0;

        boolean containsVisualGap = scene.sourceWindowIds() != null
                && scene.sourceWindowIds().stream()
                .map(byId::get)
                .filter(java.util.Objects::nonNull)
                .anyMatch(window -> "VISUAL_GAP".equals(window.type()));

        if (sourceDuration > 10.0 || containsVisualGap) {
            return CreativeFramingMode.FIT_BLUR;
        }

        return CreativeFramingMode.PORTRAIT_CENTER;
    }

    private void validateMovingScene(AnimeMomentHookCreativeScene scene,
                                     Map<String, AnimeSourceWindow> byId) {
        if (scene.sourceWindowIds() == null || scene.sourceWindowIds().isEmpty()
                || scene.sourceStartTimeSeconds() == null || scene.sourceEndTimeSeconds() == null
                || scene.sourceEndTimeSeconds() <= scene.sourceStartTimeSeconds()) {
            throw new IllegalStateException("Moving anime scenes require windows and a valid source range");
        }
        List<AnimeSourceWindow> selected = scene.sourceWindowIds().stream()
                .map(byId::get).toList();
        if (selected.stream().anyMatch(window -> window == null)) {
            throw new IllegalStateException("Moving anime scene references an unknown source window");
        }
        double allowedStart = selected.stream().mapToDouble(AnimeSourceWindow::startTimeSeconds).min().orElseThrow();
        double allowedEnd = selected.stream().mapToDouble(AnimeSourceWindow::endTimeSeconds).max().orElseThrow();
        if (scene.sourceStartTimeSeconds() < allowedStart - 0.01
                || scene.sourceEndTimeSeconds() > allowedEnd + 0.01) {
            throw new IllegalStateException("Moving anime scene exceeds its source windows");
        }
        Set<String> selectedIds = Set.copyOf(scene.sourceWindowIds());
        boolean omittedCoveredWindow = byId.values().stream().anyMatch(window ->
                window.startTimeSeconds() < scene.sourceEndTimeSeconds() - 0.01
                        && window.endTimeSeconds() > scene.sourceStartTimeSeconds() + 0.01
                        && !selectedIds.contains(window.id()));
        if (omittedCoveredWindow) {
            throw new IllegalStateException(
                    "Moving anime ranges must name every dialogue/action window they cover");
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
        int minimumSeconds = minimumPlannedNarrationSeconds(text);

        if (durationSeconds < minimumSeconds) {
            throw new IllegalStateException(
                    type
                            + " " + scriptTextRef
                            + " needs at least " + minimumSeconds
                            + " planned seconds after 1.5x narration playback, but received "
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
                sourceEndTimeSeconds - sourceStartTimeSeconds;

        if (availableSeconds + 0.01 < minimumSeconds) {
            throw new IllegalStateException(
                    "NARRATION_OVER_SOURCE " + scriptTextRef
                            + " has only " + format(availableSeconds)
                            + " seconds of moving footage but needs at least "
                            + minimumSeconds
                            + " seconds after 1.5x narration playback. "
                            + "Do not loop or speed up anime footage."
            );
        }
    }

    int minimumPlannedNarrationSeconds(String text) {
        String normalized = value(text);
        if (normalized.isBlank()) {
            return 1;
        }

        int wordCount = normalized.split("\\s+").length;
        double naturalSeconds =
                wordCount / NATURAL_NARRATION_WORDS_PER_SECOND;
        double renderedSeconds =
                naturalSeconds / NARRATION_PLAYBACK_RATE;

        return Math.max(
                1,
                (int) Math.ceil(
                        renderedSeconds + NARRATION_FIT_SAFETY_SECONDS
                )
        );
    }

    private List<Long> resolveSegmentIds(List<String> ids, Map<String, AnimeSourceWindow> byId) {
        if (ids == null) return List.of();
        Set<Long> result = new LinkedHashSet<>();
        ids.stream().map(byId::get).filter(java.util.Objects::nonNull)
                .forEach(window -> result.addAll(window.segmentIds()));
        return List.copyOf(result);
    }

    private Map<String, String> scriptReferences(AnimeMomentHookScript script) {
        Map<String, String> refs = new HashMap<>();
        refs.put("NONE", "");
        refs.put("HOOK", script.hook());
        refs.put("ENGAGEMENT_CLOSE", script.engagementClose());
        for (int index = 0; index < script.narrationBlocks().size(); index++) {
            refs.put("NARRATION_" + index, script.narrationBlocks().get(index));
        }
        return refs;
    }

    private Map<String, Object> responseSchema(AnimeMomentHookScript script) {
        List<String> references = new ArrayList<>(scriptReferences(script).keySet());
        Map<String, Object> properties = new HashMap<>();
        properties.put("order", Map.of("type", "integer"));
        properties.put("type", Map.of("type", "string", "enum", List.of(
                "PLAY_SOURCE", "NARRATION_OVER_SOURCE", "NARRATION", "END")));
        properties.put("durationSeconds", Map.of("type", "integer"));
        properties.put("sourceWindowIds", Map.of("type", "array",
                "items", Map.of("type", "string")));
        properties.put("scriptTextRef", Map.of("type", "string", "enum", references));
        properties.put("sourceStartTimeSeconds", Map.of("type", "number"));
        properties.put("sourceEndTimeSeconds", Map.of("type", "number"));
        properties.put("framing", Map.of(
                "type", "string",
                "enum", List.of("FIT_BLUR", "PORTRAIT_CENTER", "COVER_CROP")
        ));

        Map<String, Object> scene = Map.of("oneOf", List.of(
                sceneVariant(properties, List.of("order", "type", "durationSeconds",
                        "sourceWindowIds", "scriptTextRef", "sourceStartTimeSeconds",
                        "sourceEndTimeSeconds", "framing")),
                sceneVariant(properties, List.of("order", "type", "durationSeconds",
                        "sourceWindowIds", "scriptTextRef",
                        "sourceStartTimeSeconds", "sourceEndTimeSeconds", "framing")),
                sceneVariant(properties, List.of("order", "type", "durationSeconds",
                        "sourceWindowIds", "scriptTextRef",
                        "sourceStartTimeSeconds", "framing")),
                sceneVariant(properties, List.of("order", "type", "durationSeconds",
                        "sourceWindowIds", "scriptTextRef", "framing"))
        ));
        return Map.of(
                "type", "object",
                "properties", Map.of(
                        "estimatedDurationSeconds", Map.of("type", "integer"),
                        "scenes", Map.of("type", "array", "items", scene)
                ),
                "required", List.of("estimatedDurationSeconds", "scenes")
        );
    }

    private Map<String, Object> sceneVariant(Map<String, Object> properties,
                                             List<String> required) {
        return Map.of("type", "object", "properties", properties, "required", required);
    }

    private String value(String value) { return value == null ? "" : value.trim(); }
    private String format(double value) { return String.format(java.util.Locale.ROOT, "%.3f", value); }
}
