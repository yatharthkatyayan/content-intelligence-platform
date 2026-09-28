package com.yatharth.contentplatform.content.anime.moment.script;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryBeat;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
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
        return write(
                sourceContent,
                episodeSegments,
                selectedMomentSegments,
                strategy,
                null
        );
    }

    public AnimeMomentHookScript write(
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            List<SourceSegment> selectedMomentSegments,
            MomentStoryStrategy strategy,
            AnimeMomentHookStoryPlan storyPlan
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
                STORY COMPRESSION MODE
                ============================================================

                This Moment Hook is built by compressing one coherent multi-minute
                anime sequence into a shorter story, not by assembling isolated
                highlight clips.

                The supplied STORY COMPRESSION PLAN identifies:

                SOURCE_ANCHOR
                    High-value anime story regions containing dialogue, acting,
                    reaction, action, emotion, comedy, suspense, reveal, reversal,
                    explanation or payoff. The Creative Director later chooses which
                    exact subranges deserve original source audio.

                COMPRESSIBLE_GAP
                    Chronological connective material where generated narration can
                    efficiently bridge time while moving anime remains on screen.

                Write narration primarily for connective material and lower-value
                chronology around the important story regions.

                Do not write narration that paraphrases, explains, or spoils a strong
                source moment before the viewer experiences it. The later Creative
                Director decides which exact subranges should play with original audio
                and which parts are better compressed under narration.

                A strong block can compress several seconds or a longer connective
                stretch into one sentence when that preserves the causal story.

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

                If a character directly announces an attack, weapon, technique,
                revelation, or decision, do not narrate the same information back
                to the viewer.

                Example source line:

                "This is my final technique."

                DO NOT narrate:

                "He says this is his final technique."

                Example source reaction:

                "That attack should have been impossible."

                DO NOT narrate:

                "They realize the attack should have been impossible."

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

                Bad after the source footage already shows a major attack landing:

                "The hero finally uses the attack and destroys the enemy's weapon."

                The source footage already delivered that information.

                Better:

                "That should have ended the fight. Instead, it changed the stakes."

                Better:

                "What looked like the victory was actually the trigger for what
                happened next."

                These are structural examples only. Adapt them to the actual
                episode evidence instead of copying them.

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

                "Everyone thought this was the moment the fight was over."

                "The move they had been waiting for finally happened."

                "This looked like a victory until the consequence appeared."

                "What happened next completely changed the meaning of the attack."

                These are structural examples only. Adapt them to the actual
                episode and never copy them automatically.

                ============================================================
                NARRATION QUANTITY
                ============================================================

                Use only as many narration blocks as the moment actually needs.

                A small number of strong blocks is usually better than constant
                narration. The narrationBlocks array may contain from 0 up to 6
                blocks.

                Do not create extra narration simply to satisfy a count.

                Every unnecessary sentence steals time from the anime.

                Narration is played at 1.0x speed for the current validation pass.

                The anime source footage remains at normal 1.0x playback.

                ============================================================
                ENGAGEMENT CLOSE
                ============================================================

                Anime content does NOT require a generic end question.

                The final engagementClose should use whichever ending style
                the strategy selected, but it must PAY OFF the same central hook
                and story arc developed in this Short.

                The strategy's preferred engagement close is guidance, not text that
                must be copied.

                If the preferred close would feel disconnected from the actual source
                beats used by this moment, write a better anime-native close that
                matches the same endingStyle and episode evidence.

                The closing line should feel earned by the immediately preceding
                footage/narration. It should not introduce a new idea that the Short
                never established.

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

                The preferred natural-speed narration budget is approximately
                40 seconds.

                The hard maximum is 60 seconds.

                These durations describe NARRATION ONLY.

                They do not describe final video length.

                Story-rich Moment Hooks may use as much runtime as the mini-story earns, but the COMPLETE rendered video has a hard maximum of 180 seconds. Plan narration economically so preserved source anchors, hook, bridges and ending all fit under three minutes.

                Do not compress a meaningful setup -> action -> reaction ->
                consequence arc into a 30-40 second video merely for brevity.

                A strong Moment Hook should usually contain more anime footage than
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

                    0-6 short narration blocks.

                engagementClose

                    Anime-native closing line.

                estimatedNarrationDurationSeconds

                    Estimated natural-speed narration duration BEFORE the
                    renderer plays narration at 1.0x for the current validation pass.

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
                STORY COMPRESSION PLAN
                ============================================================

                %s

                ============================================================
                SELECTED STORY RANGE TRANSCRIPT
                ============================================================

                %s

                ============================================================
                FULL EPISODE TRANSCRIPT
                ============================================================

                %s

                ============================================================
                FINAL REMINDERS
                ============================================================

                The selected candidate remains the center of the Short, but the
                supplied story range is the complete mini-story the viewer should
                understand.

                Use the full episode only to understand its meaning and find
                stronger context, implications and theories.

                Preserve SOURCE_ANCHOR dialogue/action/reactions as anime footage.
                Use narration only to compress and connect COMPRESSIBLE_GAP material.

                TEASER RULE:
                When narration comes before a SOURCE_ANCHOR, create anticipation for
                what the viewer is about to experience without explaining the answer.
                Do not reveal the power mechanic, reversal, attack result, identity,
                transformation, or payoff that the next SOURCE_ANCHOR itself delivers.
                Prefer lines such as "But that was exactly the problem" over lines
                that explain why before the character/source reveals it.

                After a SOURCE_ANCHOR, narration may briefly interpret its meaning or
                bridge chronology, but should not repeat what the source dialogue just
                said.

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

                The generated narration will be played at 1.0x for the current validation pass.

                Source anime playback stays at 1.0x.

                Use fewer narration blocks when fewer blocks make the scene
                more entertaining.

                Return only JSON.
                """.formatted(
                value(sourceContent.getTitle()),
                value(sourceContent.getDescription()),
                animeContext.asPromptSection(),
                buildStrategy(strategy),
                buildStoryCompressionPlan(storyPlan),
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
                || script.narrationBlocks().size() > MODE.maximumNarrationBlocks()) {

            throw new IllegalStateException(
                    "Anime Moment Hook narration cannot exceed "
                            + MODE.maximumNarrationBlocks()
                            + " blocks"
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

    private String buildStoryCompressionPlan(
            AnimeMomentHookStoryPlan storyPlan
    ) {
        if (storyPlan == null) {
            return "(story-compression plan unavailable; preserve source audio where it carries the story)";
        }

        StringBuilder builder = new StringBuilder();
        builder.append("Narrative range: ")
                .append(storyPlan.narrativeStartSegmentId())
                .append(" -> ")
                .append(storyPlan.narrativeEndSegmentId())
                .append('\n');
        builder.append("Story arc: ")
                .append(value(storyPlan.storyArc()))
                .append('\n');

        if (storyPlan.beats() != null) {
            for (AnimeMomentHookStoryBeat beat : storyPlan.beats()) {
                if (beat == null) {
                    continue;
                }
                builder.append("BEAT ")
                        .append(beat.order())
                        .append(" | ")
                        .append(value(beat.type()))
                        .append(" | ")
                        .append(value(beat.role()))
                        .append(" | segments ")
                        .append(beat.startSegmentId())
                        .append("-")
                        .append(beat.endSegmentId())
                        .append(" | ")
                        .append(value(beat.summary()))
                        .append(" | intent: ")
                        .append(value(beat.editorialIntent()))
                        .append('\n');
            }
        }

        return builder.toString().trim();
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
                                "maxItems",
                                MODE.maximumNarrationBlocks(),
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