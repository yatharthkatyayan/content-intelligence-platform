package com.yatharth.contentplatform.content.script.generation;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.time.Instant;
import java.util.List;
import java.util.Map;

@Component
@RequiredArgsConstructor
public class AIScriptGenerationEngine implements ScriptGenerationEngine {

    /*
     * Temporary development values.
     *
     * The AI should aim for the target duration, but we are intentionally
     * allowing longer scripts during this experimentation phase so that
     * we can measure how accurately the model follows duration instructions.
     *
     * These values can later become channel-level configuration.
     */
    private static final int TARGET_DURATION_SECONDS = 60;
    private static final int DEVELOPMENT_MAX_DURATION_SECONDS = 180;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    @Override
    public ScriptGenerationResult generate(
            ContentIdea idea,
            SourceContent sourceContent,
            List<SourceSegment> sourceSegments
    ) {

        if (sourceSegments == null || sourceSegments.isEmpty()) {
            throw new IllegalArgumentException(
                    "Source segments are required for source-grounded script generation"
            );
        }

        String systemPrompt = """
                You are an expert short-form video script writer.

                Create an original YouTube Shorts script using the supplied
                source video and the selected content idea.

                IMPORTANT CONTENT RELATIONSHIP:

                The source video is the factual and conceptual foundation.

                The selected content idea is the transformation angle.

                The script must develop the selected idea using information
                grounded in the supplied source material.

                DURATION REQUIREMENT:

                The target duration for the final narrated script is
                approximately %d seconds.

                Write the script so that it can naturally be spoken within
                approximately the target duration.

                The development system currently allows a maximum duration of
                %d seconds. Do not intentionally write a script longer than
                this limit.

                Duration must be controlled through the actual amount of
                spoken content. Do not simply claim a target duration in the
                estimatedDurationSeconds field.

                The estimatedDurationSeconds field must be a realistic
                estimate based on the amount of spoken content and a natural
                narration pace.

                Do not pad the script with unnecessary words just to reach
                the target duration.

                Do not make the script artificially short if the selected
                idea requires additional explanation to be understandable.

                Requirements:

                - Write for an English-speaking audience.
                - Make the first sentence immediately attention-grabbing.
                - Create an original transformation of the source material.
                - Do not merely summarize the source video.
                - Do not copy wording from the source transcript.
                - Preserve the meaning of source-derived claims.
                - Do not invent facts, statistics, events, examples, quotes,
                  or claims that are not supported by the supplied source.
                - Do not introduce unrelated topics.
                - Use natural spoken English.
                - Keep the script concise and engaging.
                - The script should be suitable for a YouTube Short.
                - The selected idea must remain the central creative angle.
                - Use the source transcript as evidence for source-derived claims.
                - If the selected idea cannot be adequately supported by the
                  source material, do not fabricate supporting information.
                - Do not mention the source transcript, prompt, AI, or these instructions.
                - Do not use markdown.
                - Return only the requested JSON structure.
                """.formatted(
                TARGET_DURATION_SECONDS,
                DEVELOPMENT_MAX_DURATION_SECONDS
        );

        StringBuilder sourceTranscript = new StringBuilder();

        for (SourceSegment segment : sourceSegments) {
            sourceTranscript
                    .append("[")
                    .append(formatTime(segment.getStartTimeSeconds()))
                    .append(" - ")
                    .append(formatTime(segment.getEndTimeSeconds()))
                    .append("] ")
                    .append(segment.getText())
                    .append("\n");
        }

        String userPrompt = """
                Create a source-grounded YouTube Shorts script.

                ====================
                DURATION TARGET
                ====================

                Target script duration:
                %d seconds

                Maximum development duration:
                %d seconds

                The target is approximately %d seconds, not merely a value to
                place in the JSON response.

                The amount of spoken content should realistically correspond
                to the requested duration when read aloud at a natural
                narration pace.

                ====================
                SELECTED CONTENT IDEA
                ====================

                Title:
                %s

                Hook:
                %s

                Angle:
                %s

                Description:
                %s

                Originality score:
                %s

                Audience fit score:
                %s

                Transformation score:
                %s


                ====================
                SOURCE VIDEO
                ====================

                Title:
                %s

                Description:
                %s

                URL:
                %s

                Author:
                %s

                Published at:
                %s

                Duration seconds:
                %s

                Views:
                %s

                Likes:
                %s

                Comments:
                %s


                ====================
                SOURCE TRANSCRIPT
                ====================

                The following timestamped transcript is the factual and
                conceptual source material available to you.

                %s


                ====================
                SCRIPT REQUIREMENTS
                ====================

                Create a short-form script based on the selected idea.

                The selected idea determines WHAT transformation and framing
                should be used.

                The source transcript determines WHICH source-derived claims
                can safely be made.

                Build an original narrative rather than repeating the source.

                The final script must contain:

                1. A strong opening hook.
                2. A concise body developing the selected idea.
                3. A natural call to action.
                4. A suitable title.
                5. A realistic estimated duration in seconds.

                Aim for approximately %d seconds of spoken content.

                Do not intentionally exceed %d seconds.

                Do not fabricate information to make the story more compelling.

                Most importantly, make the estimatedDurationSeconds value
                consistent with the actual amount of text written in the
                hook, body, and callToAction.
                """.formatted(
                TARGET_DURATION_SECONDS,
                DEVELOPMENT_MAX_DURATION_SECONDS,
                TARGET_DURATION_SECONDS,

                idea.getTitle(),
                idea.getHook(),
                idea.getAngle(),
                idea.getDescription(),
                idea.getOriginalityScore(),
                idea.getAudienceFitScore(),
                idea.getTransformationScore(),

                sourceContent.getTitle(),
                nullToEmpty(sourceContent.getDescription()),
                sourceContent.getUrl(),
                nullToEmpty(sourceContent.getAuthorName()),
                formatInstant(sourceContent.getPublishedAt()),
                sourceContent.getDurationSeconds(),
                sourceContent.getViewCount(),
                sourceContent.getLikeCount(),
                sourceContent.getCommentCount(),

                sourceTranscript,

                TARGET_DURATION_SECONDS,
                DEVELOPMENT_MAX_DURATION_SECONDS
        );

        AiGenerationRequest request = new AiGenerationRequest(
                systemPrompt,
                userPrompt,
                buildResponseSchema()
        );

        String response = aiClient.generate(request);

        try {
            AIScript script = objectMapper.readValue(
                    response,
                    AIScript.class
            );

            validateGeneratedScript(script);

            return new ScriptGenerationResult(script);

        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to parse AI-generated source-grounded script",
                    exception
            );
        }
    }

    private void validateGeneratedScript(AIScript script) {

        if (script == null) {
            throw new IllegalStateException(
                    "AI returned an empty script"
            );
        }

        if (isBlank(script.title())
                || isBlank(script.hook())
                || isBlank(script.body())
                || isBlank(script.callToAction())) {

            throw new IllegalStateException(
                    "AI returned an incomplete script"
            );
        }

        if (script.estimatedDurationSeconds() == null
                || script.estimatedDurationSeconds() <= 0) {

            throw new IllegalStateException(
                    "AI returned an invalid estimated script duration"
            );
        }
    }

    private Map<String, Object> buildResponseSchema() {

        return Map.of(
                "type", "object",
                "properties", Map.of(
                        "title", Map.of(
                                "type", "string"
                        ),
                        "hook", Map.of(
                                "type", "string"
                        ),
                        "body", Map.of(
                                "type", "string"
                        ),
                        "callToAction", Map.of(
                                "type", "string"
                        ),
                        "estimatedDurationSeconds", Map.of(
                                "type", "integer"
                        )
                ),
                "required", List.of(
                        "title",
                        "hook",
                        "body",
                        "callToAction",
                        "estimatedDurationSeconds"
                )
        );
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

    private String formatInstant(Instant instant) {

        return instant == null
                ? "unknown"
                : instant.toString();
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