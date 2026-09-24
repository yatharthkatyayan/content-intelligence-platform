package com.yatharth.contentplatform.content.moment.script;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.anime.AnimeEpisodeContext;
import com.yatharth.contentplatform.source.anime.AnimeEpisodeContextProvider;
import com.yatharth.contentplatform.source.anime.AnimeShortMode;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Component
@RequiredArgsConstructor
public class AIStoryScriptWriter
        implements StoryScriptWriter {

    private static final int TARGET_DURATION_SECONDS = 60;
    private static final int DEVELOPMENT_MAX_DURATION_SECONDS = 180;

    private static final int MIN_NARRATION_BLOCKS = 4;
    private static final int MAX_NARRATION_BLOCKS = 8;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;
    private final AnimeEpisodeContextProvider animeEpisodeContextProvider;

    @Override
    public StoryScript write(
            SourceContent sourceContent,
            List<SourceSegment> selectedSourceSegments,
            MomentStoryStrategy strategy
    ) {

        validateInput(
                selectedSourceSegments,
                strategy
        );

        String sourceMaterial =
                buildSourceMaterial(
                        selectedSourceSegments
                );

        String storyStrategy =
                buildStoryStrategy(
                        strategy
                );

        AnimeEpisodeContext animeContext =
                animeEpisodeContextProvider.resolve(sourceContent);
        AnimeShortMode animeShortMode = resolveAnimeShortMode(
                animeContext,
                strategy.contentMode()
        );
        int targetDurationSeconds = animeShortMode == null
                ? TARGET_DURATION_SECONDS
                : animeShortMode.narrationTargetDurationSeconds();
        int maximumDurationSeconds = animeShortMode == null
                ? DEVELOPMENT_MAX_DURATION_SECONDS
                : animeShortMode.maximumNarrationDurationSeconds();
        int minimumNarrationBlocks = animeShortMode == null
                ? MIN_NARRATION_BLOCKS
                : animeShortMode.minimumNarrationBlocks();
        int maximumNarrationBlocks = animeShortMode == null
                ? MAX_NARRATION_BLOCKS
                : animeShortMode.maximumNarrationBlocks();

        String systemPrompt = """
                You are an expert short-form video script writer.

                Your job is to turn an approved story strategy into a
                compelling short-form video narration.

                The narration duration target is supplied below. It is a
                narration budget, not the final video length. Anime modes
                intentionally leave substantial timeline space for moving
                source footage.

                The final script should feel like a story unfolding, not a
                lecture.

                ==========================================
                STORY PRINCIPLE
                ==========================================

                Maintain tension.

                Make the viewer want to hear the next sentence.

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

                Do not explain everything immediately.

                Do not front-load background information.

                Do not turn the video into an educational lecture.

                The viewer should progressively discover what happened.

                ==========================================
                HOOK
                ==========================================

                Start with the strongest hook from the story strategy.

                You may rewrite it if doing so makes it:

                - shorter
                - more natural
                - more conversational
                - more curiosity-driven

                Do not weaken a strong hook merely to make it neutral.

                ==========================================
                NARRATION
                ==========================================

                Write concise narration blocks.

                Each narration block should normally be one or two short
                sentences.

                Every block should move the story forward.

                Avoid:

                - long explanations
                - academic language
                - unnecessary definitions
                - generic introductions
                - repetitive statements
                - filler
                - obvious AI-generated phrasing

                Prefer natural spoken language.

                Write for someone watching a Short, not someone reading an
                article.

                ==========================================
                SOURCE GROUNDING
                ==========================================

                The supplied source transcript is the factual basis.

                The story strategy may contain creative framing.

                Preserve useful creative framing.

                However, do not invent factual claims that are not supported
                by the source material.

                Do not invent:

                - statistics
                - quotes
                - events
                - motivations
                - technical capabilities
                - outcomes
                - statements from people
                - claims about organizations

                If the source itself uses uncertain language, preserve the
                appropriate uncertainty.

                ==========================================
                SUSPENSE
                ==========================================

                Do not reveal the entire story in the first narration block.

                Create progression.

                Example structure:

                "They put the AI inside a digital cage."

                "No internet. No outside access."

                "Then something went wrong."

                "The system found a way out."

                "It went online, finished the task... and came back."

                "So how much control do we actually have?"

                This is an example of pacing, not text to copy.

                ==========================================
                ENDING
                ==========================================

                End with the engagement close from the story strategy or a
                stronger natural version of it.

                For ordinary non-anime source videos this may be an open
                question. Anime modes may instead use a theory tease, power
                implication, character take, cliffhanger, hidden detail,
                prediction, or concise payoff line.

                Avoid generic:

                "What do you think?"

                "Let me know in the comments."

                "Follow for more."

                The final line itself should create the engagement
                opportunity.

                ==========================================
                DURATION
                ==========================================

                Aim for approximately %d seconds.

                Do not intentionally exceed %d seconds.

                The source footage does NOT need to cover the entire final
                duration.

                The narration and source footage are separate components.

                Do not add narration simply to reach the duration.

                ==========================================
                OUTPUT
                ==========================================

                Return:

                title
                    A concise title describing the story.

                hook
                    The opening spoken hook.

                narrationBlocks
                    %d-%d concise narration blocks.

                endingQuestion
                    Legacy field name for the final engagement line. For
                    ordinary content it may be a question. For anime it does
                    NOT need to be a question.

                estimatedDurationSeconds
                    A realistic estimate based on the actual amount of spoken
                    narration.

                Do not provide visual instructions.

                Do not specify camera movements.

                Do not specify captions.

                Do not specify transitions.

                Do not specify music.

                Do not specify zooms or effects.

                The Creative Director will handle those decisions later.

                Return only JSON.
                """.formatted(
                targetDurationSeconds,
                maximumDurationSeconds,
                minimumNarrationBlocks,
                maximumNarrationBlocks
        ) + animeScriptInstructions(animeContext, animeShortMode);

        String userPrompt = """
                Write the short-form video script using the approved story
                strategy below.

                ================================
                SOURCE VIDEO
                ================================

                Title:
                %s

                Description:
                %s

                ================================
                SELECTED SOURCE MOMENT
                ================================

                %s

                ================================
                APPROVED STORY STRATEGY
                ================================

                %s

                ================================
                SCRIPT REQUIREMENTS
                ================================

                Target duration:
                %d seconds

                Maximum development duration:
                %d seconds

                The selected source moment is the anchor of the story.

                Do not assume the source footage needs to fill the entire
                Short.

                The final video can use original narration, explanation,
                pauses, freeze frames and other creative treatment around the
                source moment.

                Keep the story tense.

                Keep the narration concise.

                Do not turn the story into a lecture.

                Do not force a conclusion on the viewer.

                Return only JSON.
                """.formatted(
                nullToEmpty(sourceContent.getTitle()),
                nullToEmpty(sourceContent.getDescription()),
                sourceMaterial,
                storyStrategy,
                targetDurationSeconds,
                maximumDurationSeconds
        ) + animeContext.asPromptSection();

        AiGenerationRequest request =
                new AiGenerationRequest(
                        systemPrompt,
                        userPrompt,
                        buildResponseSchema()
                );

        String response =
                aiClient.generate(request);

        try {

            StoryScript script =
                    objectMapper.readValue(
                            response,
                            StoryScript.class
                    );

            validateResult(
                    script,
                    minimumNarrationBlocks,
                    maximumNarrationBlocks,
                    maximumDurationSeconds
            );

            return script;

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "Failed to parse AI-generated story script",
                    exception
            );
        }
    }

    private void validateInput(
            List<SourceSegment> selectedSourceSegments,
            MomentStoryStrategy strategy
    ) {

        if (selectedSourceSegments == null
                || selectedSourceSegments.isEmpty()) {

            throw new IllegalArgumentException(
                    "Selected source segments are required"
            );
        }

        if (strategy == null) {

            throw new IllegalArgumentException(
                    "Story strategy is required"
            );
        }
    }

    private void validateResult(
            StoryScript script,
            int minimumNarrationBlocks,
            int maximumNarrationBlocks,
            int maximumDurationSeconds
    ) {

        if (script == null) {

            throw new IllegalStateException(
                    "AI returned an empty story script"
            );
        }

        if (isBlank(script.title())) {

            throw new IllegalStateException(
                    "Script title is required"
            );
        }

        if (isBlank(script.hook())) {

            throw new IllegalStateException(
                    "Script hook is required"
            );
        }

        if (script.narrationBlocks() == null
                || script.narrationBlocks().size()
                < minimumNarrationBlocks
                || script.narrationBlocks().size()
                > maximumNarrationBlocks) {

            throw new IllegalStateException(
                    "Script narration must contain between "
                            + minimumNarrationBlocks
                            + " and "
                            + maximumNarrationBlocks
                            + " blocks"
            );
        }

        for (String narrationBlock :
                script.narrationBlocks()) {

            if (isBlank(narrationBlock)) {

                throw new IllegalStateException(
                        "Narration blocks cannot contain blank values"
                );
            }
        }

        if (isBlank(script.endingQuestion())) {

            throw new IllegalStateException(
                    "Ending question is required"
            );
        }

        if (script.estimatedDurationSeconds() == null
                || script.estimatedDurationSeconds() <= 0) {

            throw new IllegalStateException(
                    "Estimated duration must be positive"
            );
        }

        if (script.estimatedDurationSeconds()
                > maximumDurationSeconds) {

            throw new IllegalStateException(
                    "Estimated duration exceeds development maximum"
            );
        }
    }

    private String buildSourceMaterial(
            List<SourceSegment> selectedSourceSegments
    ) {

        StringBuilder builder =
                new StringBuilder();

        for (SourceSegment segment :
                selectedSourceSegments) {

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

        return builder.toString();
    }

    private String buildStoryStrategy(
            MomentStoryStrategy strategy
    ) {

        StringBuilder builder =
                new StringBuilder();

        builder
                .append("Core fact:\n")
                .append(strategy.coreFact())
                .append("\n\n");

        builder
                .append("Hook:\n")
                .append(strategy.hook())
                .append("\n\n");

        builder
                .append("Story beats:\n");

        for (int i = 0;
             i < strategy.storyBeats().size();
             i++) {

            builder
                    .append(i + 1)
                    .append(". ")
                    .append(strategy.storyBeats().get(i))
                    .append("\n");
        }

        builder.append("\n");

        builder
                .append("Creative angle:\n")
                .append(strategy.creativeAngle())
                .append("\n\n");

        builder
                .append("Open question / legacy close:\n")
                .append(strategy.openQuestion())
                .append("\n\n");

        if (!isBlank(strategy.retentionStyle())) {
            builder.append("Anime retention style:\n")
                    .append(strategy.retentionStyle())
                    .append("\n\n");
        }

        if (!isBlank(strategy.endingStyle())) {
            builder.append("Anime ending style:\n")
                    .append(strategy.endingStyle())
                    .append("\n\n");
        }

        if (!isBlank(strategy.episodeSignificance())) {
            builder.append("Episode significance:\n")
                    .append(strategy.episodeSignificance())
                    .append("\n\n");
        }

        if (!isBlank(strategy.engagementClose())) {
            builder.append("Anime engagement close:\n")
                    .append(strategy.engagementClose())
                    .append("\n");
        }

        return builder.toString();
    }

    private Map<String, Object> buildResponseSchema() {

        Map<String, Object> scriptSchema =
                new HashMap<>();

        scriptSchema.put(
                "type",
                "object"
        );

        scriptSchema.put(
                "properties",
                Map.of(
                        "title",
                        Map.of(
                                "type",
                                "string"
                        ),

                        "hook",
                        Map.of(
                                "type",
                                "string"
                        ),

                        "narrationBlocks",
                        Map.of(
                                "type",
                                "array",
                                "items",
                                Map.of(
                                        "type",
                                        "string"
                                )
                        ),

                        "endingQuestion",
                        Map.of(
                                "type",
                                "string"
                        ),

                        "estimatedDurationSeconds",
                        Map.of(
                                "type",
                                "integer"
                        )
                )
        );

        scriptSchema.put(
                "required",
                List.of(
                        "title",
                        "hook",
                        "narrationBlocks",
                        "endingQuestion",
                        "estimatedDurationSeconds"
                )
        );

        return scriptSchema;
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

    private AnimeShortMode resolveAnimeShortMode(
            AnimeEpisodeContext context,
            String contentMode
    ) {
        if (!context.animeSource() || contentMode == null || contentMode.isBlank()) {
            return null;
        }

        try {
            return AnimeShortMode.valueOf(contentMode);
        } catch (IllegalArgumentException exception) {
            throw new IllegalArgumentException(
                    "Unsupported anime short mode: " + contentMode,
                    exception
            );
        }
    }

    private String animeScriptInstructions(
            AnimeEpisodeContext context,
            AnimeShortMode mode
    ) {
        if (!context.animeSource()) {
            return "";
        }

        return """

                ==========================================
                ANIME SHORT REQUIREMENTS
                ==========================================

                Write for an anime fan, not for someone reading a recap.
                Preserve the scene's entertainment value: character attitude,
                danger, humor, rivalry, surprise, emotion, power, mystery,
                and payoff.

                Follow the strategy's retentionStyle. The same source scene
                should feel different when framed as HYPE, MYSTERY, THEORY,
                POWER_SCALE, CHARACTER, EMOTIONAL, COMEDY, REVEAL, or
                FORESHADOW. Do not flatten those treatments into the same
                neutral narration voice.

                Use episodeSignificance only when it makes the selected moment
                more compelling. Whole-episode context exists to improve the
                framing; it is not permission to dump lore into the script.

                The hook must create a specific open loop and make the viewer
                want to SEE the source moment. Do not spoil the decisive
                dubbed line/action in the opening narration.

                NARRATION HAS ONLY FOUR JOBS:

                1. minimum context the viewer needs before a source beat,
                2. anticipation that makes the next anime clip stronger,
                3. interpretation/theory/power implication the episode does
                   not directly say,
                4. a short bridge between source beats.

                HARD RULE: never spend a narration block paraphrasing a line
                the viewer just heard or is about to hear. If the anime says
                "Drink... Nozarashi," do not follow it with narration saying
                "He says Drink, Nozarashi." Let the source own that moment.

                HARD RULE: do not explain an obvious reaction immediately
                after showing it. Add meaning the source itself does not
                already provide.

                Keep narration blocks short. Prefer one sentence. Two short
                sentences are acceptable only when required for a theory or
                context bridge.

                Anime narration is rendered at approximately 1.5x playback
                speed after synthesis. estimatedDurationSeconds must estimate
                the natural pre-speed narration duration. The renderer will
                shorten the audible narration; use that saved time for anime
                footage, not extra explanation.

                The final endingQuestion field is a legacy name. For anime,
                write the engagementClose in the strategy's endingStyle. It
                may be a statement. Never automatically end with "what do you
                think?" or another generic creator CTA.
                """ + animeModeScriptInstructions(mode);
    }

    private String animeModeScriptInstructions(AnimeShortMode mode) {
        if (mode == AnimeShortMode.EPISODE_RECAP) {
            return """

                MODE: EPISODE_RECAP
                Tell the episode as a compressed entertainment story. Open on
                the central problem/reversal, then move through chronological
                setup, complication, escalation, turn/reveal, and payoff.
                Preserve several memorable dubbed moments and reactions. Do
                not list events like a wiki summary, and do not spend the
                ending on a generic engagement question when the episode has
                a stronger consequence or unresolved tension to land on.
                """;
        }

        if (mode == AnimeShortMode.MOMENT_HOOK) {
            return """

                MODE: MOMENT_HOOK
                Build one satisfying mini-arc around the selected decisive
                moment. Use approximately 3-5 narration blocks total. The
                source footage should do most of the entertaining work.

                Recommended rhythm:

                SHORT HOOK -> SOURCE SETUP -> SOURCE BUILD -> OPTIONAL BRIDGE
                -> SOURCE PAYOFF -> SHORT ORIGINAL IMPLICATION -> SOURCE
                REACTION/AFTERMATH -> ANIME-NATIVE CLOSE.

                Do not create five narration blocks merely because five are
                allowed. Three strong blocks are better than five redundant
                ones.
                """;
        }

        return "";
    }

}
