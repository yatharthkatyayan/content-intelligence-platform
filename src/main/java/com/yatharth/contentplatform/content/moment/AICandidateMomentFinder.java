package com.yatharth.contentplatform.content.moment;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.time.Instant;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Component
@RequiredArgsConstructor
public class AICandidateMomentFinder
        implements CandidateMomentFinder {

    private static final int MAX_CANDIDATES = 5;
    private static final int MAX_SEGMENTS_PER_CANDIDATE = 4;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    @Override
    public CandidateMomentResult find(
            SourceContent sourceContent,
            List<SourceSegment> sourceSegments
    ) {

        if (sourceSegments == null || sourceSegments.isEmpty()) {
            throw new IllegalArgumentException(
                    "Source segments are required for candidate moment discovery"
            );
        }

        String systemPrompt = """
                You are an expert short-form video content analyst.

                Your task is to identify potentially interesting moments
                inside a source video that could serve as the foundation
                for an original YouTube Short.

                IMPORTANT:

                You are NOT writing the final script.

                You are NOT selecting footage to fill a target video duration.

                You are NOT trying to maximize the amount of source footage.

                Instead, identify moments that are genuinely interesting,
                surprising, useful, emotionally engaging, thought-provoking,
                controversial, visually meaningful, or otherwise capable of
                supporting an original short-form story.

                The source transcript is divided into timestamped segments.

                Return segment IDs rather than inventing timestamps.

                A candidate may contain one or several adjacent or closely
                related segments when they together form a coherent moment.

                Prefer a small number of strong moments over many weak ones.

                A strong candidate should have enough substance for an
                original creator to build additional narration, explanation,
                context, commentary, or a question around it.

                The source footage does NOT need to cover the entire final
                Short.

                The final Short may contain substantially more original
                narration and creative treatment than source footage.

                Candidate evaluation should consider:

                - Interestingness.
                - Narrative potential.
                - Surprise or curiosity.
                - Clarity.
                - Emotional or intellectual engagement.
                - Potential for original commentary.
                - Whether the moment can act as an anchor for a short story.
                - Whether the moment is understandable from the supplied
                  source material.

                Avoid selecting:

                - Generic introductions.
                - Greetings.
                - Sponsor messages.
                - Repetitive statements.
                - Administrative content.
                - Segments with little informational value.
                - Moments that require unsupported external facts.
                - Long stretches that contain no distinct idea.

                Do not fabricate facts.

                Do not invent quotes.

                Do not invent events.

                Do not infer unsupported claims about people or organizations.

                The reason and storyAngle must be grounded in the supplied
                source material.

                Return only the requested JSON structure.
                """;

        String userPrompt = """
                Identify the strongest candidate moments from this source
                video.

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
                TIMESTAMPED SOURCE SEGMENTS
                ====================

                Each segment has a stable database ID.

                You MUST use these IDs when identifying candidate moments.

                Do not invent segment IDs.

                %s


                ====================
                CANDIDATE REQUIREMENTS
                ====================

                Return at most %d candidate moments.

                Each candidate may contain at most %d segment IDs.

                Prefer segments that are adjacent or closely related.

                Rank candidates by their potential to become the central
                source moment of an original short-form story.

                The interestScore should be an integer from 0 to 100.

                Do not give every candidate the same score unless that is
                genuinely justified.

                For each candidate provide:

                1. segmentIds
                   The exact source segment IDs forming the moment.

                2. reason
                   Why this moment is interesting based only on the supplied
                   source material.

                3. storyAngle
                   A possible original narrative angle that a creator could
                   develop around this moment.

                4. interestScore
                   A 0-100 assessment of the moment's short-form potential.

                Remember:

                The purpose is to discover interesting source moments.

                Do not try to construct the final 60-second video.

                Do not try to select enough footage to fill a duration.

                Return only JSON.
                """.formatted(
                sourceContent.getTitle(),
                nullToEmpty(sourceContent.getDescription()),
                sourceContent.getUrl(),
                nullToEmpty(sourceContent.getAuthorName()),
                formatInstant(sourceContent.getPublishedAt()),
                sourceContent.getDurationSeconds(),
                sourceContent.getViewCount(),
                sourceContent.getLikeCount(),
                sourceContent.getCommentCount(),
                buildSegmentTranscript(sourceSegments),
                MAX_CANDIDATES,
                MAX_SEGMENTS_PER_CANDIDATE
        );

        AiGenerationRequest request =
                new AiGenerationRequest(
                        systemPrompt,
                        userPrompt,
                        buildResponseSchema()
                );

        String response = aiClient.generate(request);

        try {

            CandidateMomentResult result =
                    objectMapper.readValue(
                            response,
                            CandidateMomentResult.class
                    );

            validateResult(
                    result,
                    sourceSegments
            );

            return result;

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "Failed to parse AI-generated candidate moments",
                    exception
            );
        }
    }

    private void validateResult(
            CandidateMomentResult result,
            List<SourceSegment> sourceSegments
    ) {

        if (result == null || result.candidates() == null) {
            throw new IllegalStateException(
                    "AI returned an empty candidate moment result"
            );
        }

        if (result.candidates().isEmpty()) {
            throw new IllegalStateException(
                    "AI did not identify any candidate moments"
            );
        }

        if (result.candidates().size() > MAX_CANDIDATES) {
            throw new IllegalStateException(
                    "AI returned too many candidate moments"
            );
        }

        Set<Long> validSegmentIds =
                sourceSegments.stream()
                        .map(SourceSegment::getId)
                        .collect(java.util.stream.Collectors.toSet());

        for (CandidateMoment candidate : result.candidates()) {

            validateCandidate(
                    candidate,
                    validSegmentIds
            );
        }
    }

    private void validateCandidate(
            CandidateMoment candidate,
            Set<Long> validSegmentIds
    ) {

        if (candidate == null) {
            throw new IllegalStateException(
                    "AI returned a null candidate moment"
            );
        }

        if (candidate.segmentIds() == null
                || candidate.segmentIds().isEmpty()) {

            throw new IllegalStateException(
                    "Candidate moment must contain at least one segment ID"
            );
        }

        if (candidate.segmentIds().size()
                > MAX_SEGMENTS_PER_CANDIDATE) {

            throw new IllegalStateException(
                    "Candidate moment contains too many segments"
            );
        }

        Set<Long> uniqueSegmentIds =
                new HashSet<>(candidate.segmentIds());

        if (uniqueSegmentIds.size()
                != candidate.segmentIds().size()) {

            throw new IllegalStateException(
                    "Candidate moment contains duplicate segment IDs"
            );
        }

        for (Long segmentId : candidate.segmentIds()) {

            if (segmentId == null
                    || !validSegmentIds.contains(segmentId)) {

                throw new IllegalStateException(
                        "Candidate moment contains an invalid segment ID: "
                                + segmentId
                );
            }
        }

        if (isBlank(candidate.reason())) {
            throw new IllegalStateException(
                    "Candidate moment reason is required"
            );
        }

        if (isBlank(candidate.storyAngle())) {
            throw new IllegalStateException(
                    "Candidate moment story angle is required"
            );
        }

        if (candidate.interestScore() == null
                || candidate.interestScore() < 0
                || candidate.interestScore() > 100) {

            throw new IllegalStateException(
                    "Candidate moment interest score must be between 0 and 100"
            );
        }
    }

    private String buildSegmentTranscript(
            List<SourceSegment> sourceSegments
    ) {

        StringBuilder transcript =
                new StringBuilder();

        for (SourceSegment segment : sourceSegments) {

            transcript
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
                    .append("] ")
                    .append(segment.getText())
                    .append("\n");
        }

        return transcript.toString();
    }

    private Map<String, Object> buildResponseSchema() {

        Map<String, Object> candidateSchema =
                Map.of(
                        "type", "object",

                        "properties", Map.of(
                                "segmentIds", Map.of(
                                        "type", "array",
                                        "items", Map.of(
                                                "type", "integer"
                                        )
                                ),

                                "reason", Map.of(
                                        "type", "string"
                                ),

                                "storyAngle", Map.of(
                                        "type", "string"
                                ),

                                "interestScore", Map.of(
                                        "type", "integer"
                                )
                        ),

                        "required", List.of(
                                "segmentIds",
                                "reason",
                                "storyAngle",
                                "interestScore"
                        )
                );

        return Map.of(
                "type", "object",

                "properties", Map.of(
                        "candidates", Map.of(
                                "type", "array",
                                "items", candidateSchema
                        )
                ),

                "required", List.of(
                        "candidates"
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