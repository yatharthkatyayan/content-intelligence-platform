package com.yatharth.contentplatform.content.generation.script;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.generation.story.ProvidedImageAsset;
import com.yatharth.contentplatform.content.generation.story.StoryBrief;
import com.yatharth.contentplatform.content.generation.story.StoryFact;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Component
@RequiredArgsConstructor
public class AIStoryNarrationGenerator
        implements StoryNarrationGenerator {

    private static final int DEFAULT_DURATION_SECONDS = 30;
    private static final int MIN_BEATS = 6;
    private static final int MAX_BEATS = 12;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    @Override
    public NarrationScript generate(
            StoryBrief storyBrief
    ) {

        validateInput(storyBrief);

        int targetDuration =
                storyBrief.targetDurationSeconds() == null
                        ? DEFAULT_DURATION_SECONDS
                        : storyBrief.targetDurationSeconds();

        int targetBeatCount =
                calculateTargetBeatCount(
                        targetDuration
                );

        String systemPrompt = """
                You are an expert short-form video storyteller.

                Your task is to create spoken narration for a vertical
                short-form video.

                This is NOT a long-form article.

                This is NOT a lecture.

                This is NOT a slideshow script.

                The narration must feel intentionally written for a fast,
                engaging Short.

                ==========================================
                STORY STRUCTURE
                ==========================================

                Prefer:

                HOOK
                ->
                SETUP
                ->
                DEVELOPMENT
                ->
                REVEAL
                ->
                PAYOFF
                ->
                ENDING

                The exact number of beats may vary.

                Every beat must move the story forward.

                Avoid repeating the same information.

                ==========================================
                VISUAL PACING
                ==========================================

                The narration will later be paired with frequently changing
                images.

                Therefore write short semantic beats.

                A beat should normally represent roughly 1.5 to 3.5 seconds
                of speech.

                Do not put several unrelated ideas into one beat.

                Do not create long paragraphs.

                For a roughly 20-30 second Short, prefer approximately
                8-12 meaningfully distinct beats when the story supports it.

                ==========================================
                HOOK
                ==========================================

                The first beat must immediately create curiosity.

                Avoid generic openings such as:

                "Today we're going to talk about..."

                "Did you know..."

                unless that phrasing is genuinely the strongest hook.

                Start directly with the interesting idea.

                ==========================================
                FACTUAL GROUNDING
                ==========================================

                Use only the supplied facts, script, topic, context, and
                image descriptions as factual grounding.

                Do not invent:

                - statistics
                - quotes
                - dates
                - events
                - discoveries
                - technical claims
                - motivations
                - outcomes

                If information is uncertain, preserve that uncertainty.

                ==========================================
                INPUT MODES
                ==========================================

                FACTS_FIRST:
                Build the story from the supplied topic and facts.

                SCRIPT_FIRST:
                Preserve the factual meaning and important wording from the
                supplied script, but restructure it into short visual beats
                when useful.

                IMAGE_FIRST:
                Use the image descriptions and supplied topic/goal to derive
                a coherent story that those images can support.

                ==========================================
                ENDING
                ==========================================

                End with a satisfying payoff, implication, or natural
                question.

                Do not automatically use:

                "What do you think?"

                "Follow for more."

                "Like and subscribe."

                ==========================================
                OUTPUT
                ==========================================

                Return JSON containing:

                title

                hook

                ending

                estimatedDurationSeconds

                beats

                Each beat must contain:

                order
                role
                text
                estimatedDurationSeconds

                Allowed role values:

                HOOK
                SETUP
                DEVELOPMENT
                EXPLANATION
                REVEAL
                PAYOFF
                ENDING

                The first beat must use role HOOK.

                The final beat must use role ENDING.

                hook must exactly match the text of the first beat.

                ending must exactly match the text of the final beat.

                Return only JSON.
                """;

        String userPrompt = """
                Create the narration for the following non-video Short.

                ==========================================
                INPUT MODE
                ==========================================

                %s

                ==========================================
                TITLE
                ==========================================

                %s

                ==========================================
                TOPIC
                ==========================================

                %s

                ==========================================
                GOAL
                ==========================================

                %s

                ==========================================
                AUDIENCE
                ==========================================

                %s

                ==========================================
                TARGET DURATION
                ==========================================

                %d seconds

                Target approximately %d narration beats.

                ==========================================
                EXISTING SCRIPT
                ==========================================

                %s

                ==========================================
                FACTS
                ==========================================

                %s

                ==========================================
                AVAILABLE IMAGE DESCRIPTIONS
                ==========================================

                %s

                The image descriptions are context only.

                Do not write awkward narration merely to force every image
                into the story.

                The later visual planner will decide which images to use.

                Return only JSON.
                """.formatted(
                storyBrief.inputMode(),
                nullToEmpty(storyBrief.title()),
                nullToEmpty(storyBrief.topic()),
                nullToEmpty(storyBrief.goal()),
                nullToEmpty(storyBrief.audience()),
                targetDuration,
                targetBeatCount,
                nullToEmpty(storyBrief.script()),
                formatFacts(storyBrief.facts()),
                formatImages(storyBrief.images())
        );

        String response =
                aiClient.generate(
                        new AiGenerationRequest(
                                systemPrompt,
                                userPrompt,
                                buildResponseSchema()
                        )
                );

        try {

            NarrationScript narrationScript =
                    objectMapper.readValue(
                            response,
                            NarrationScript.class
                    );

            validateResult(
                    narrationScript,
                    targetDuration
            );

            return narrationScript;

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "Failed to parse AI-generated narration script",
                    exception
            );
        }
    }

    private void validateInput(
            StoryBrief storyBrief
    ) {

        if (storyBrief == null) {
            throw new IllegalArgumentException(
                    "Story brief is required"
            );
        }

        if (storyBrief.inputMode() == null) {
            throw new IllegalArgumentException(
                    "Story input mode is required"
            );
        }
    }

    private void validateResult(
            NarrationScript narrationScript,
            int targetDuration
    ) {

        if (narrationScript == null) {
            throw new IllegalStateException(
                    "AI returned an empty narration script"
            );
        }

        if (isBlank(narrationScript.title())) {
            throw new IllegalStateException(
                    "Narration title is required"
            );
        }

        if (isBlank(narrationScript.hook())) {
            throw new IllegalStateException(
                    "Narration hook is required"
            );
        }

        if (isBlank(narrationScript.ending())) {
            throw new IllegalStateException(
                    "Narration ending is required"
            );
        }

        if (narrationScript.beats() == null
                || narrationScript.beats().size() < MIN_BEATS
                || narrationScript.beats().size() > MAX_BEATS) {

            throw new IllegalStateException(
                    "Narration must contain between "
                            + MIN_BEATS
                            + " and "
                            + MAX_BEATS
                            + " beats"
            );
        }

        List<NarrationBeat> beats =
                narrationScript.beats();

        for (int index = 0; index < beats.size(); index++) {

            NarrationBeat beat =
                    beats.get(index);

            if (beat == null) {
                throw new IllegalStateException(
                        "Narration beat cannot be null"
                );
            }

            if (beat.order() != index + 1) {

                throw new IllegalStateException(
                        "Narration beat order must be sequential starting at 1"
                );
            }

            if (isBlank(beat.role())) {
                throw new IllegalStateException(
                        "Narration beat role is required"
                );
            }

            if (isBlank(beat.text())) {
                throw new IllegalStateException(
                        "Narration beat text is required"
                );
            }

            if (beat.estimatedDurationSeconds() == null
                    || beat.estimatedDurationSeconds() <= 0) {

                throw new IllegalStateException(
                        "Narration beat duration must be positive"
                );
            }
        }

        NarrationBeat first =
                beats.getFirst();

        NarrationBeat last =
                beats.getLast();

        if (!"HOOK".equalsIgnoreCase(first.role())) {
            throw new IllegalStateException(
                    "First narration beat must use role HOOK"
            );
        }

        if (!"ENDING".equalsIgnoreCase(last.role())) {
            throw new IllegalStateException(
                    "Final narration beat must use role ENDING"
            );
        }

        if (!narrationScript.hook()
                .equals(first.text())) {

            throw new IllegalStateException(
                    "Narration hook must exactly match first beat text"
            );
        }

        if (!narrationScript.ending()
                .equals(last.text())) {

            throw new IllegalStateException(
                    "Narration ending must exactly match final beat text"
            );
        }

        if (narrationScript.estimatedDurationSeconds() == null
                || narrationScript.estimatedDurationSeconds() <= 0) {

            throw new IllegalStateException(
                    "Narration estimated duration must be positive"
            );
        }

        int maximumAllowed =
                Math.max(
                        targetDuration + 15,
                        targetDuration * 2
                );

        if (narrationScript.estimatedDurationSeconds()
                > maximumAllowed) {

            throw new IllegalStateException(
                    "Narration duration is unexpectedly longer than target"
            );
        }
    }

    private int calculateTargetBeatCount(
            int targetDurationSeconds
    ) {

        int calculated =
                (int) Math.round(
                        targetDurationSeconds / 2.5
                );

        return Math.max(
                MIN_BEATS,
                Math.min(
                        MAX_BEATS,
                        calculated
                )
        );
    }

    private String formatFacts(
            List<StoryFact> facts
    ) {

        if (facts == null || facts.isEmpty()) {
            return "None provided.";
        }

        return facts.stream()
                .map(fact ->
                        fact.order()
                                + ". "
                                + fact.text()
                )
                .collect(
                        Collectors.joining("\n")
                );
    }

    private String formatImages(
            List<ProvidedImageAsset> images
    ) {

        if (images == null || images.isEmpty()) {
            return "None provided.";
        }

        return images.stream()
                .map(image ->
                        """
                        Asset ID: %s
                        Description: %s
                        """.formatted(
                                nullToEmpty(image.assetId()),
                                nullToEmpty(image.description())
                        ).trim()
                )
                .collect(
                        Collectors.joining("\n\n")
                );
    }

    private Map<String, Object> buildResponseSchema() {

        Map<String, Object> beatSchema =
                new HashMap<>();

        beatSchema.put(
                "type",
                "object"
        );

        beatSchema.put(
                "properties",
                Map.of(
                        "order",
                        Map.of(
                                "type",
                                "integer"
                        ),
                        "role",
                        Map.of(
                                "type",
                                "string"
                        ),
                        "text",
                        Map.of(
                                "type",
                                "string"
                        ),
                        "estimatedDurationSeconds",
                        Map.of(
                                "type",
                                "number"
                        )
                )
        );

        beatSchema.put(
                "required",
                List.of(
                        "order",
                        "role",
                        "text",
                        "estimatedDurationSeconds"
                )
        );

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
                        "ending",
                        Map.of(
                                "type",
                                "string"
                        ),
                        "estimatedDurationSeconds",
                        Map.of(
                                "type",
                                "integer"
                        ),
                        "beats",
                        Map.of(
                                "type",
                                "array",
                                "items",
                                beatSchema
                        )
                )
        );

        scriptSchema.put(
                "required",
                List.of(
                        "title",
                        "hook",
                        "ending",
                        "estimatedDurationSeconds",
                        "beats"
                )
        );

        return scriptSchema;
    }

    private boolean isBlank(
            String value
    ) {
        return value == null
                || value.isBlank();
    }

    private String nullToEmpty(
            String value
    ) {
        return value == null
                ? ""
                : value;
    }
}