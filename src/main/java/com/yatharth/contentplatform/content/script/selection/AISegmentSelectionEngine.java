package com.yatharth.contentplatform.content.script.selection;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;

@Component
@RequiredArgsConstructor
public class AISegmentSelectionEngine implements SegmentSelectionEngine {

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    @Override
    public SegmentSelectionResult select(
            Script script,
            List<SourceSegment> sourceSegments
    ) {
        if (sourceSegments.isEmpty()) {
            return new SegmentSelectionResult(List.of());
        }

        String systemPrompt = """
        You are an expert video editor selecting source footage
        for a YouTube Shorts script.

        Your task is to select the transcript segments that best
        support the supplied script.

        The supplied segments have already been filtered by a
        deterministic relevance system. You must make the final
        selection from these candidates.

        Rules:
        - Select only segments from the supplied list.
        - Never invent segment IDs.
        - Do not modify or rewrite transcript text.
        - Prefer segments that directly support the script's claims,
          ideas, examples, or narrative.
        - Prefer a small number of highly relevant segments.
        - Avoid selecting redundant segments.
        - Preserve the logical order of the source segments.
        - Return only the requested JSON structure.
        """;

        String segmentContext = sourceSegments.stream()
                .map(segment -> """
                        Segment ID: %d
                        Segment index: %d
                        Start: %d seconds
                        End: %d seconds
                        Text: %s
                        """.formatted(
                        segment.getId(),
                        segment.getSegmentIndex(),
                        segment.getStartTimeSeconds(),
                        segment.getEndTimeSeconds(),
                        segment.getText()
                ))
                .reduce("", (a, b) -> a + "\n" + b);

        String userPrompt = """
                Select the best source transcript segments for this script.

                SCRIPT TITLE:
                %s

                SCRIPT HOOK:
                %s

                SCRIPT BODY:
                %s

                CALL TO ACTION:
                %s

                CANDIDATE SOURCE SEGMENTS:
                %s
                """.formatted(
                script.getTitle(),
                script.getHook(),
                script.getBody(),
                script.getCallToAction(),
                segmentContext
        );

        AiGenerationRequest request = new AiGenerationRequest(
                systemPrompt,
                userPrompt,
                buildResponseSchema()
        );

        String response = aiClient.generate(request);

        try {
            List<SelectedSegment> selectedSegments =
                    objectMapper.readValue(
                            response,
                            new TypeReference<List<SelectedSegment>>() {
                            }
                    );

            return new SegmentSelectionResult(selectedSegments);

        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to parse AI-selected source segments",
                    exception
            );
        }
    }

    private Map<String, Object> buildResponseSchema() {
        Map<String, Object> selectedSegmentSchema = Map.of(
                "type", "object",
                "properties", Map.of(
                        "sourceSegmentId",
                        Map.of("type", "integer"),

                        "selectionOrder",
                        Map.of("type", "integer"),

                        "relevanceScore",
                        Map.of("type", "number")
                ),
                "required", List.of(
                        "sourceSegmentId",
                        "selectionOrder",
                        "relevanceScore"
                )
        );

        return Map.of(
                "type", "array",
                "items", selectedSegmentSchema
        );
    }
}