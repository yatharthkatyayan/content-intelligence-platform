package com.yatharth.contentplatform.content.moment.script;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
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

        String systemPrompt = """
                You are an expert short-form video script writer.

                Your job is to turn an approved story strategy into a
                compelling short-form video narration.

                The target is approximately 60 seconds.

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

                End with the open question from the story strategy or a
                stronger natural version of it.

                The ending should invite genuine thought or disagreement.

                Avoid generic:

                "What do you think?"

                "Let me know in the comments."

                "Follow for more."

                The question itself should create the engagement opportunity.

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
                    The final open-ended question.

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
                TARGET_DURATION_SECONDS,
                DEVELOPMENT_MAX_DURATION_SECONDS,
                MIN_NARRATION_BLOCKS,
                MAX_NARRATION_BLOCKS
        );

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
                TARGET_DURATION_SECONDS,
                DEVELOPMENT_MAX_DURATION_SECONDS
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

            StoryScript script =
                    objectMapper.readValue(
                            response,
                            StoryScript.class
                    );

            validateResult(script);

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
            StoryScript script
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
                < MIN_NARRATION_BLOCKS
                || script.narrationBlocks().size()
                > MAX_NARRATION_BLOCKS) {

            throw new IllegalStateException(
                    "Script narration must contain between "
                            + MIN_NARRATION_BLOCKS
                            + " and "
                            + MAX_NARRATION_BLOCKS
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
                > DEVELOPMENT_MAX_DURATION_SECONDS) {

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
                .append("Open question:\n")
                .append(strategy.openQuestion())
                .append("\n");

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
}