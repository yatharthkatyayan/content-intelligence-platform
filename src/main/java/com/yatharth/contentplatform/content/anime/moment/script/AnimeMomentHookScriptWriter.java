package com.yatharth.contentplatform.content.anime.moment.script;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.source.anime.AnimeEpisodeContext;
import com.yatharth.contentplatform.source.anime.AnimeEpisodeContextProvider;
import com.yatharth.contentplatform.source.anime.AnimeShortMode;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Component
@RequiredArgsConstructor
public class AnimeMomentHookScriptWriter {

    private static final AnimeShortMode MODE =
            AnimeShortMode.MOMENT_HOOK;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;
    private final AnimeEpisodeContextProvider animeEpisodeContextProvider;

    public AnimeMomentHookScript write(
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            List<SourceSegment> selectedMomentSegments,
            MomentStoryStrategy strategy
    ) {

        validateInput(
                sourceContent,
                episodeSegments,
                selectedMomentSegments,
                strategy
        );

        AnimeEpisodeContext animeContext =
                animeEpisodeContextProvider.resolve(
                        sourceContent
                );

        if (!animeContext.animeSource()) {
            throw new IllegalArgumentException(
                    "AnimeMomentHookScriptWriter requires an anime source"
            );
        }

        String systemPrompt = """
                You are the anime short-form story writer for an
                entertainment-first video platform.

                You are NOT writing a generic explainer.

                You are NOT writing a factual educational recap.

                You are turning one strong moment from an anime episode into
                a highly engaging short-form story for anime viewers.

                ============================================================
                PRIMARY GOAL
                ============================================================

                Maximize viewer retention while preserving the entertainment
                value of the anime scene.

                The anime itself is already entertaining.

                Your narration exists to make the anime footage MORE
                compelling.

                It must not replace the anime.

                It must not describe what the viewer can already see or hear.

                ============================================================
                THE SOURCE VIDEO IS THE STAR
                ============================================================

                Moving anime footage should carry:

                - dialogue
                - action
                - reactions
                - reveals
                - transformations
                - comedy timing
                - emotional beats
                - attacks
                - visual spectacle
                - character expressions
                - confrontation

                Narration should only provide value that the anime itself
                cannot efficiently provide.

                ============================================================
                NARRATION HAS FOUR VALID JOBS
                ============================================================

                A narration block should do at least one of these:

                1. create anticipation for the next anime clip,
                2. provide minimum context required to understand the clip,
                3. add interpretation, theory, power implication or character
                   meaning,
                4. connect two anime beats without killing momentum.

                If a narration block does none of these, remove it.

                ============================================================
                NEVER PARAPHRASE THE SOURCE
                ============================================================

                This is extremely important.

                If Zaraki says:

                "Drink... Nozarashi."

                DO NOT narrate:

                "He says Drink, Nozarashi."

                If characters say:

                "His sword wasn't a constant-release type."

                DO NOT narrate:

                "They realize his sword wasn't a constant-release type."

                The viewer already heard it.

                Use narration to add something new.

                ============================================================
                SOURCE-REDUNDANCY TEST
                ============================================================

                The selected moment transcript is not narration material.

                It is primarily material the viewer should WATCH and HEAR.

                Before keeping any narration block, compare its central claim
                against the selected moment transcript and the visible event.

                If the block mainly tells the viewer:

                - what a character just said,
                - what attack just happened,
                - what weapon just broke,
                - what transformation just occurred,
                - what reaction is already obvious,
                - or any other fact the adjacent anime footage can communicate,

                REWRITE OR REMOVE IT.

                The strategy coreFact is planning context.

                DO NOT simply convert the coreFact into narration.

                ============================================================
                SOURCE-CLAIM FIDELITY
                ============================================================

                Preserve the strongest wording actually supported by the selected
                episode context. Do not exaggerate source events for hype.

                In particular, words such as:

                - chip
                - crack
                - break
                - shatter
                - destroy
                - kill
                - defeat

                are NOT interchangeable.

                If the episode/dialogue only supports "chipped", do not upgrade it
                to "shattered" or "destroyed". If later selected footage clearly
                establishes a stronger event, that stronger wording is allowed.

                When strategy wording conflicts with the selected transcript, prefer
                the selected episode evidence.

                Bad after showing Zaraki release Nozarashi and damage Hoffnung:

                "When he finally calls out his sword's name, he does the
                impossible and shatters Gerard's indestructible weapon."

                The source footage already delivered that payoff.

                Better:

                "That should have ended the fight. Against Gerard, it only
                made things worse."

                Better:

                "Breaking Hoffnung looked like the victory. It was actually
                the trigger."

                These examples demonstrate the rule only. Do not copy them
                automatically.

                ============================================================
                FORWARD-MOTION RULE
                ============================================================

                Every narration block must move the viewer FORWARD.

                A strong block should primarily do at least one of these:

                - make the NEXT source beat more anticipated,
                - explain why the PREVIOUS beat changes the stakes,
                - reveal a consequence that is not obvious from the footage,
                - add a theory or interpretation,
                - add character meaning or power implication,
                - connect two separated source beats with necessary context.

                Prefer contrast and consequence language such as:

                - "but"
                - "instead"
                - "the problem was"
                - "what makes this worse"
                - "that should have..."
                - "which means..."

                only when naturally appropriate.

                Narration must not function as an audio description track.

                ============================================================
                RETENTION TREATMENT
                ============================================================

                The supplied strategy contains a retentionStyle.

                Follow it strongly.

                Possible styles include:

                HYPE

                    Make the viewer feel that something enormous is about to
                    happen.

                POWER_SCALE

                    Frame the scene around how dangerous, absurd or
                    unexpected the character's power is.

                THEORY

                    Explore an interesting possibility or interpretation.

                MYSTERY

                    Withhold an important explanation and make the viewer
                    want the answer.

                CHARACTER

                    Frame the scene around what it reveals about the
                    character.

                EMOTIONAL

                    Emphasize relationships, loss, fear, sacrifice or
                    personal stakes.

                REVEAL

                    Build toward a surprising piece of information.

                FORESHADOW

                    Make the viewer notice something whose significance only
                    becomes obvious afterward.

                COMEDY

                    Preserve comedic timing and character reactions.

                ============================================================
                FICTIONAL THEORY / SPECULATION
                ============================================================

                This is fictional entertainment.

                Interesting theories and interpretations ARE allowed.

                A theory does not need to be confirmed canon.

                However, distinguish speculation from an episode event.

                Good:

                "This might explain why..."

                "One possibility is..."

                "Which makes you wonder whether..."

                "This could mean..."

                Bad:

                inventing a scene and pretending it happened in the episode.

                The objective is not academic canon policing.

                The objective is creating interesting anime discussion
                without falsely describing footage that does not exist.

                ============================================================
                WHOLE EPISODE UNDERSTANDING
                ============================================================

                You receive the entire episode transcript.

                Use it to understand:

                - what led to the selected moment,
                - what happens afterward,
                - character relationships,
                - stakes,
                - reveal significance,
                - consequences,
                - possible theories,
                - callbacks,
                - escalation.

                Do NOT turn the Short into an episode recap.

                The selected moment remains the center of this video.

                Whole-episode context exists to make the moment smarter and
                more engaging.

                ============================================================
                HOOK
                ============================================================

                The hook should open an information or emotional loop.

                It should make the viewer want to SEE the next anime scene.

                Avoid explaining the payoff before the viewer gets there.

                Examples of useful anime-hook structures:

                "Gerard had one weapon nobody was supposed to break."

                "Zaraki finally used the one thing everyone thought he
                already had."

                "This looked like the moment Gerard finally lost."

                "Breaking this sword should have ended the fight."

                These are structural examples only.

                Do not copy them automatically.

                ============================================================
                NARRATION QUANTITY
                ============================================================

                Use between 2 and 5 narration blocks.

                IMPORTANT:

                This is a maximum creative budget, not a target to fill.

                If two narration blocks are enough, use two.

                If three are stronger, use three.

                Do not create extra narration simply to satisfy a count.

                Every unnecessary sentence steals time from the anime.

                Narration is later played at approximately 1.5x speed.

                The anime source footage remains at normal 1.0x playback.

                ============================================================
                ENGAGEMENT CLOSE
                ============================================================

                Anime content does NOT require a generic end question.

                The final engagementClose should use whichever ending style
                the strategy selected.

                Useful forms include:

                THEORY_TEASE

                    tease a larger possibility.

                POWER_IMPLICATION

                    finish with what this means for the character's strength
                    or opponent.

                CHARACTER_TAKE

                    leave the viewer with an interpretation of the
                    character.

                CLIFFHANGER

                    stop on an unresolved consequence.

                HIDDEN_DETAIL

                    reveal or tease something easy to miss.

                PREDICTION

                    offer a plausible interpretation of what follows.

                PAYOFF_LINE

                    finish with one strong statement that lands the story.

                Avoid:

                "What do you think?"

                "Comment below."

                "Follow for more."

                "Would you agree?"

                The line itself should create discussion.

                ============================================================
                PACING
                ============================================================

                The target natural-speed narration budget is approximately
                35 seconds.

                The hard maximum is 50 seconds.

                These durations describe NARRATION ONLY.

                They do not describe final video length.

                A strong Moment Hook may contain far more anime footage than
                generated narration.

                ============================================================
                OUTPUT
                ============================================================

                Return JSON containing exactly:

                title

                    Short entertaining title.

                hook

                    Opening narration.

                narrationBlocks

                    2-5 short narration blocks.

                engagementClose

                    Anime-native closing line.

                estimatedNarrationDurationSeconds

                    Estimated natural-speed narration duration BEFORE the
                    renderer applies the 1.5x narration playback rate.

                Return only JSON.
                """;

        String userPrompt = """
                Build the anime MOMENT_HOOK script.

                ============================================================
                ANIME
                ============================================================

                Title:
                %s

                Description:
                %s

                ============================================================
                ANIME METADATA
                ============================================================

                %s

                ============================================================
                APPROVED MOMENT STRATEGY
                ============================================================

                %s

                ============================================================
                SELECTED MOMENT TRANSCRIPT
                ============================================================

                %s

                ============================================================
                FULL EPISODE TRANSCRIPT
                ============================================================

                %s

                ============================================================
                FINAL REMINDERS
                ============================================================

                The selected moment is the center of the Short.

                Use the full episode only to understand its meaning and find
                stronger context, implications and theories.

                Preserve anime dialogue and action as anime footage.

                Do not narrate dialogue that the viewer can hear directly.

                Do not explain obvious visual reactions.

                Preserve source-claim precision. Do not strengthen words like
                chipped/broken/shattered/destroyed beyond what the selected episode
                context actually supports.

                Do not turn the supplied strategy coreFact into a descriptive
                narration sentence.

                Each narration block must add anticipation, consequence,
                interpretation, theory, character meaning, power implication,
                or necessary connective context that the source itself does not
                already deliver.

                FINAL SELF-CHECK:

                For every narration block ask:
                "If the adjacent anime footage were played with its original
                audio, would this sentence mostly repeat what the viewer just
                saw or heard?"

                If yes, rewrite or remove that block before returning JSON.

                The generated narration will later be played at 1.5x speed.

                Source anime playback stays at 1.0x.

                Use fewer narration blocks when fewer blocks make the scene
                more entertaining.

                Return only JSON.
                """.formatted(
                value(sourceContent.getTitle()),
                value(sourceContent.getDescription()),
                animeContext.asPromptSection(),
                buildStrategy(strategy),
                buildTranscript(selectedMomentSegments),
                buildTranscript(episodeSegments)
        );

        AiGenerationRequest request =
                new AiGenerationRequest(
                        systemPrompt,
                        userPrompt,
                        responseSchema()
                );

        String response =
                aiClient.generate(request);

        try {

            AnimeMomentHookScript result =
                    objectMapper.readValue(
                            response,
                            AnimeMomentHookScript.class
                    );

            validateResult(result);

            return result;

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "Failed to parse AI-generated anime moment-hook script",
                    exception
            );
        }
    }

    private void validateInput(
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            List<SourceSegment> selectedMomentSegments,
            MomentStoryStrategy strategy
    ) {

        if (sourceContent == null) {
            throw new IllegalArgumentException(
                    "Source content is required"
            );
        }

        if (episodeSegments == null
                || episodeSegments.isEmpty()) {
            throw new IllegalArgumentException(
                    "Full episode transcript is required"
            );
        }

        if (selectedMomentSegments == null
                || selectedMomentSegments.isEmpty()) {
            throw new IllegalArgumentException(
                    "Selected anime moment is required"
            );
        }

        if (strategy == null) {
            throw new IllegalArgumentException(
                    "Anime story strategy is required"
            );
        }
    }

    private void validateResult(
            AnimeMomentHookScript script
    ) {

        if (script == null) {
            throw new IllegalStateException(
                    "AI returned an empty anime script"
            );
        }

        if (isBlank(script.title())) {
            throw new IllegalStateException(
                    "Anime script title is required"
            );
        }

        if (isBlank(script.hook())) {
            throw new IllegalStateException(
                    "Anime script hook is required"
            );
        }

        if (script.narrationBlocks() == null
                || script.narrationBlocks().size() < 2
                || script.narrationBlocks().size() > 5) {

            throw new IllegalStateException(
                    "Anime Moment Hook narration must contain between 2 and 5 blocks"
            );
        }

        for (String block : script.narrationBlocks()) {

            if (isBlank(block)) {
                throw new IllegalStateException(
                        "Anime narration blocks cannot be blank"
                );
            }
        }

        if (isBlank(script.engagementClose())) {
            throw new IllegalStateException(
                    "Anime engagement close is required"
            );
        }

        if (script.estimatedNarrationDurationSeconds() == null
                || script.estimatedNarrationDurationSeconds() <= 0) {

            throw new IllegalStateException(
                    "Anime narration duration must be positive"
            );
        }

        if (script.estimatedNarrationDurationSeconds()
                > MODE.maximumNarrationDurationSeconds()) {

            throw new IllegalStateException(
                    "Anime narration exceeds the "
                            + MODE.maximumNarrationDurationSeconds()
                            + " second natural-speed narration budget"
            );
        }
    }

    private String buildStrategy(
            MomentStoryStrategy strategy
    ) {

        StringBuilder builder =
                new StringBuilder();

        append(
                builder,
                "Core fact",
                strategy.coreFact()
        );

        append(
                builder,
                "Hook",
                strategy.hook()
        );

        if (strategy.storyBeats() != null
                && !strategy.storyBeats().isEmpty()) {

            builder.append("Story beats:\n");

            for (int index = 0;
                 index < strategy.storyBeats().size();
                 index++) {

                builder
                        .append(index + 1)
                        .append(". ")
                        .append(strategy.storyBeats().get(index))
                        .append("\n");
            }

            builder.append("\n");
        }

        append(
                builder,
                "Creative angle",
                strategy.creativeAngle()
        );

        append(
                builder,
                "Retention style",
                strategy.retentionStyle()
        );

        append(
                builder,
                "Ending style",
                strategy.endingStyle()
        );

        append(
                builder,
                "Episode significance",
                strategy.episodeSignificance()
        );

        append(
                builder,
                "Preferred engagement close",
                strategy.engagementClose()
        );

        return builder.toString();
    }

    private String buildTranscript(
            List<SourceSegment> segments
    ) {

        StringBuilder builder =
                new StringBuilder();

        for (SourceSegment segment : segments) {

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
                    .append(value(segment.getText()))
                    .append("\n\n");
        }

        return builder.toString();
    }

    private Map<String, Object> responseSchema() {

        Map<String, Object> schema =
                new HashMap<>();

        schema.put(
                "type",
                "object"
        );

        schema.put(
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
                                "minItems",
                                2,
                                "maxItems",
                                5,
                                "items",
                                Map.of(
                                        "type",
                                        "string"
                                )
                        ),

                        "engagementClose",
                        Map.of(
                                "type",
                                "string"
                        ),

                        "estimatedNarrationDurationSeconds",
                        Map.of(
                                "type",
                                "integer"
                        )
                )
        );

        schema.put(
                "required",
                List.of(
                        "title",
                        "hook",
                        "narrationBlocks",
                        "engagementClose",
                        "estimatedNarrationDurationSeconds"
                )
        );

        return schema;
    }

    private void append(
            StringBuilder builder,
            String title,
            String text
    ) {

        if (isBlank(text)) {
            return;
        }

        builder
                .append(title)
                .append(":\n")
                .append(text)
                .append("\n\n");
    }

    private String formatTime(
            Integer seconds
    ) {

        if (seconds == null) {
            return "unknown";
        }

        int minutes =
                seconds / 60;

        int remainingSeconds =
                seconds % 60;

        return String.format(
                "%02d:%02d",
                minutes,
                remainingSeconds
        );
    }

    private String value(
            String value
    ) {

        return value == null
                ? ""
                : value;
    }

    private boolean isBlank(
            String value
    ) {

        return value == null
                || value.isBlank();
    }
}