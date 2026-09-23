package com.yatharth.contentplatform.content.generation.visual;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.generation.script.NarrationBeat;
import com.yatharth.contentplatform.content.generation.script.NarrationScript;
import com.yatharth.contentplatform.content.generation.story.ProvidedImageAsset;
import com.yatharth.contentplatform.content.generation.story.StoryBrief;
import com.yatharth.contentplatform.content.generation.visual.asset.VisualAssetSearchService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

@Slf4j
@Component
@RequiredArgsConstructor
public class AIVisualBeatPlanner
        implements VisualBeatPlanner {

    private static final int CANDIDATES_PER_BEAT = 5;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;
    private final VisualAssetSearchService visualAssetSearchService;

    @Override
    public VisualBeatPlan plan(
            StoryBrief storyBrief,
            NarrationScript narrationScript
    ) {

        validateInput(
                storyBrief,
                narrationScript
        );

        List<ProvidedImageAsset> candidateImages =
                resolveCandidateImages(
                        storyBrief,
                        narrationScript
                );

        if (candidateImages.isEmpty()) {

            throw new IllegalStateException(
                    "No suitable curated visual assets were found"
            );
        }

        log.info(
                "[VISUAL-PLANNER] Using {} candidate assets",
                candidateImages.size()
        );

        String systemPrompt = """
                You are the visual editor for a vertical short-form video.

                Your job is to assign the most relevant provided image to
                every narration beat.

                IMPORTANT:

                You are NOT allowed to invent image assets.

                You are NOT allowed to invent URLs.

                You must select only one of the supplied asset IDs.

                The application will resolve the selected asset ID back to
                its authoritative URL.

                Use the supplied image descriptions to decide relevance.

                Every narration beat must receive one image.

                Choose the image that best supports the meaning of that
                specific narration beat.

                Prefer semantic relevance over visual variety.

                Reusing an image is allowed when it remains the best
                semantic match.

                However, avoid repeatedly choosing one image when other
                equally relevant assets exist.

                For every beat, briefly describe what the visual should
                communicate in visualIntent.

                Do not rewrite narration.

                narrationText must exactly equal the supplied narration
                beat text.

                Do not merge beats.

                Do not split beats.

                Return exactly one visual beat per narration beat and
                preserve the same order.

                OUTPUT:

                {
                  "beats": [
                    {
                      "order": 1,
                      "narrationText": "...",
                      "visualIntent": "...",
                      "selectedImageAssetId": "...",
                      "selectedImageUrl": "",
                      "selectedImageDescription": "",
                      "estimatedDurationSeconds": 2.5
                    }
                  ]
                }

                selectedImageUrl and selectedImageDescription must be empty
                strings.

                The application will populate them from the authoritative
                asset library.

                Return only JSON.
                """;

        String userPrompt = """
                Plan visuals for this Short.

                STORY TITLE:
                %s

                TOPIC:
                %s

                GOAL:
                %s

                NARRATION BEATS:

                %s

                AVAILABLE CURATED IMAGE ASSETS:

                %s

                Select exactly one supplied asset ID for every narration
                beat.

                The visual plan must contain exactly %d beats.

                Return only JSON.
                """.formatted(
                nullToEmpty(
                        narrationScript.title()
                ),
                nullToEmpty(
                        storyBrief.topic()
                ),
                nullToEmpty(
                        storyBrief.goal()
                ),
                formatNarrationBeats(
                        narrationScript.beats()
                ),
                formatImages(
                        candidateImages
                ),
                narrationScript.beats()
                        .size()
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

            VisualBeatPlan aiPlan =
                    objectMapper.readValue(
                            response,
                            VisualBeatPlan.class
                    );

            return validateAndResolveAssets(
                    narrationScript,
                    candidateImages,
                    aiPlan
            );

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "Failed to parse AI-generated visual beat plan",
                    exception
            );
        }
    }

    private List<ProvidedImageAsset> resolveCandidateImages(
            StoryBrief storyBrief,
            NarrationScript narrationScript
    ) {

        /*
         * Explicit assets are still supported.
         *
         * This is useful for IMAGE_FIRST and debugging.
         */
        if (storyBrief.images() != null
                && !storyBrief.images().isEmpty()) {

            log.info(
                    "[VISUAL-PLANNER] Using {} explicitly provided images",
                    storyBrief.images().size()
            );

            return storyBrief.images();
        }

        log.info(
                "[VISUAL-PLANNER] No images supplied. Searching curated library."
        );

        Map<String, ProvidedImageAsset> uniqueAssets =
                new LinkedHashMap<>();

        for (NarrationBeat beat :
                narrationScript.beats()) {

            String query =
                    buildBeatSearchQuery(
                            storyBrief,
                            beat
                    );

            List<ProvidedImageAsset> matches =
                    visualAssetSearchService.search(
                            query,
                            CANDIDATES_PER_BEAT
                    );

            for (ProvidedImageAsset match :
                    matches) {

                uniqueAssets.putIfAbsent(
                        match.assetId(),
                        match
                );
            }
        }

        /*
         * Topic-level fallback if individual narration searches
         * produced nothing.
         */
        if (uniqueAssets.isEmpty()
                && storyBrief.topic() != null) {

            visualAssetSearchService
                    .search(
                            storyBrief.topic(),
                            10
                    )
                    .forEach(
                            asset ->
                                    uniqueAssets.putIfAbsent(
                                            asset.assetId(),
                                            asset
                                    )
                    );
        }

        log.info(
                "[VISUAL-PLANNER] Curated search produced {} unique candidate assets",
                uniqueAssets.size()
        );

        return List.copyOf(
                uniqueAssets.values()
        );
    }

    private String buildBeatSearchQuery(
            StoryBrief storyBrief,
            NarrationBeat beat
    ) {

        StringBuilder query =
                new StringBuilder();

        if (storyBrief.topic() != null
                && !storyBrief.topic().isBlank()) {

            query.append(
                    storyBrief.topic()
            );

            query.append(' ');
        }

        query.append(
                beat.text()
        );

        return query.toString();
    }

    private VisualBeatPlan validateAndResolveAssets(
            NarrationScript narrationScript,
            List<ProvidedImageAsset> candidateImages,
            VisualBeatPlan aiPlan
    ) {

        if (aiPlan == null
                || aiPlan.beats() == null) {

            throw new IllegalStateException(
                    "AI returned an empty visual beat plan"
            );
        }

        if (aiPlan.beats().size()
                != narrationScript.beats().size()) {

            throw new IllegalStateException(
                    "Visual beat count must exactly match narration beat count"
            );
        }

        Map<String, ProvidedImageAsset> assetsById =
                candidateImages.stream()
                        .collect(
                                Collectors.toMap(
                                        ProvidedImageAsset::assetId,
                                        Function.identity()
                                )
                        );

        List<VisualBeat> resolvedBeats =
                aiPlan.beats()
                        .stream()
                        .map(aiBeat -> {

                            int index =
                                    aiBeat.order() - 1;

                            if (index < 0
                                    || index >= narrationScript
                                    .beats()
                                    .size()) {

                                throw new IllegalStateException(
                                        "Visual beat order is outside narration range"
                                );
                            }

                            NarrationBeat narrationBeat =
                                    narrationScript
                                            .beats()
                                            .get(
                                                    index
                                            );

                            if (aiBeat.order()
                                    != narrationBeat.order()) {

                                throw new IllegalStateException(
                                        "Visual beat order must match narration beat order"
                                );
                            }

                            if (!narrationBeat.text()
                                    .equals(
                                            aiBeat.narrationText()
                                    )) {

                                throw new IllegalStateException(
                                        "Visual beat narration text must exactly match narration script"
                                );
                            }

                            if (isBlank(
                                    aiBeat.selectedImageAssetId()
                            )) {

                                throw new IllegalStateException(
                                        "Visual beat must select an image asset"
                                );
                            }

                            ProvidedImageAsset selectedAsset =
                                    assetsById.get(
                                            aiBeat.selectedImageAssetId()
                                    );

                            if (selectedAsset == null) {

                                throw new IllegalStateException(
                                        "AI selected unknown image asset ID: "
                                                + aiBeat.selectedImageAssetId()
                                );
                            }

                            return new VisualBeat(
                                    aiBeat.order(),
                                    narrationBeat.text(),
                                    aiBeat.visualIntent(),
                                    selectedAsset.assetId(),
                                    selectedAsset.url(),
                                    selectedAsset.description(),
                                    narrationBeat
                                            .estimatedDurationSeconds()
                            );
                        })
                        .toList();

        return new VisualBeatPlan(
                resolvedBeats
        );
    }

    private void validateInput(
            StoryBrief storyBrief,
            NarrationScript narrationScript
    ) {

        if (storyBrief == null) {

            throw new IllegalArgumentException(
                    "Story brief is required"
            );
        }

        if (narrationScript == null
                || narrationScript.beats() == null
                || narrationScript.beats().isEmpty()) {

            throw new IllegalArgumentException(
                    "Narration script with beats is required"
            );
        }
    }

    private String formatNarrationBeats(
            List<NarrationBeat> beats
    ) {

        return beats.stream()
                .map(beat ->
                        """
                        Beat %d
                        Role: %s
                        Duration: %.2f seconds
                        Text: %s
                        """.formatted(
                                beat.order(),
                                beat.role(),
                                beat.estimatedDurationSeconds(),
                                beat.text()
                        ).trim()
                )
                .collect(
                        Collectors.joining(
                                "\n\n"
                        )
                );
    }

    private String formatImages(
            List<ProvidedImageAsset> images
    ) {

        return images.stream()
                .map(image ->
                        """
                        Asset ID: %s
                        Description: %s
                        """.formatted(
                                image.assetId(),
                                image.description()
                        ).trim()
                )
                .collect(
                        Collectors.joining(
                                "\n\n"
                        )
                );
    }

    private Map<String, Object> buildResponseSchema() {

        Map<String, Object> visualBeatSchema =
                new HashMap<>();

        visualBeatSchema.put(
                "type",
                "object"
        );

        visualBeatSchema.put(
                "properties",
                Map.of(
                        "order",
                        Map.of(
                                "type",
                                "integer"
                        ),
                        "narrationText",
                        Map.of(
                                "type",
                                "string"
                        ),
                        "visualIntent",
                        Map.of(
                                "type",
                                "string"
                        ),
                        "selectedImageAssetId",
                        Map.of(
                                "type",
                                "string"
                        ),
                        "selectedImageUrl",
                        Map.of(
                                "type",
                                "string"
                        ),
                        "selectedImageDescription",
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

        visualBeatSchema.put(
                "required",
                List.of(
                        "order",
                        "narrationText",
                        "visualIntent",
                        "selectedImageAssetId",
                        "selectedImageUrl",
                        "selectedImageDescription",
                        "estimatedDurationSeconds"
                )
        );

        return Map.of(
                "type",
                "object",
                "properties",
                Map.of(
                        "beats",
                        Map.of(
                                "type",
                                "array",
                                "items",
                                visualBeatSchema
                        )
                ),
                "required",
                List.of(
                        "beats"
                )
        );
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