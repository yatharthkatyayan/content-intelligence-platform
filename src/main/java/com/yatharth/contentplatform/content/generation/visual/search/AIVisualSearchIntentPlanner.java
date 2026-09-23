package com.yatharth.contentplatform.content.generation.visual.search;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.generation.script.NarrationBeat;
import com.yatharth.contentplatform.content.generation.script.NarrationScript;
import com.yatharth.contentplatform.content.generation.story.StoryBrief;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

@Slf4j
@Component
@RequiredArgsConstructor
public class AIVisualSearchIntentPlanner
        implements VisualSearchIntentPlanner {

    private static final int MIN_CANDIDATES = 4;
    private static final int MAX_CANDIDATES = 8;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    @Override
    public VisualSearchIntentPlan plan(
            StoryBrief storyBrief,
            NarrationScript narrationScript
    ) {

        validateInput(
                storyBrief,
                narrationScript
        );

        log.info(
                "[VISUAL-SEARCH-INTENT] Planning search intents for {} narration beats",
                narrationScript.beats().size()
        );

        String systemPrompt = """
                You are a visual research director for short-form vertical videos.

                Your task is NOT to select images.

                Your task is to decide what concrete visual material should
                be searched for to support every narration beat.

                SEARCH QUERY RULES:

                1. Generate exactly 3 search queries per narration beat.

                2. These are STOCK-ASSET SEARCH TERMS, not descriptions
                or image-generation prompts.

                3. Each query should normally contain 1 to 3 meaningful words.
                Use 4 words only when the extra word is essential.

                4. Order the three queries from MOST SPECIFIC to MOST BROAD:

                   Query 1 = specific visual for this narration beat.
                   Query 2 = broader version of the same visual idea.
                   Query 3 = broad main story subject that is still useful
                             if the specific searches return no usable media.

                Example for a flamingo story:

                Narration:
                "The pigments build up in their feathers."

                GOOD ordered queries:
                - flamingo feathers
                - pink flamingo
                - flamingo

                Another example:

                Narration:
                "They also eat tiny brine shrimp."

                GOOD ordered queries:
                - brine shrimp
                - flamingo feeding
                - flamingo

                5. Queries must contain concrete things that stock-media
                search engines are likely to index.

                Prefer:
                - animals
                - people
                - objects
                - places
                - simple visible actions
                - visible details
                - environments

                Avoid abstract explanations.

                GOOD:
                - flamingo chick
                - pink flamingo
                - flamingo
                - brine shrimp
                - algae pond

                BAD:
                - show a baby grey flamingo chick in a nest
                - flamingo beak filtering food through water
                - why flamingos become pink
                - their body processes those pigments
                - fascinating animal explanation

                6. Preserve the main story subject in broader queries.

                For a flamingo story, prefer:
                - flamingo

                over generic terms such as:
                - bird
                - feathers

                7. Do not make all three queries narrow synonyms.

                The final query exists specifically as a resilient fallback
                search when a stock-media provider cannot satisfy the more
                precise visual request.

                8. visualIntent should describe what the viewer should
                understand visually.

                9. narrationText must exactly match the supplied narration.

                10. Preserve beat order exactly.

                11. desiredCandidateCount should normally be between 5 and 8.

                Return exactly one search-intent object per narration beat.

                OUTPUT:

                {
                  "intents": [
                    {
                      "beatOrder": 1,
                      "narrationText": "...",
                      "visualIntent": "...",
                      "searchQueries": [
                        "...",
                        "...",
                        "..."
                      ],
                      "desiredCandidateCount": 6
                    }
                  ]
                }

                Return only JSON.
                """;

        String userPrompt = """
                Create visual search intents for this Short.

                STORY TITLE:
                %s

                TOPIC:
                %s

                GOAL:
                %s

                NARRATION:

                %s

                Generate search intents for exactly %d narration beats.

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
                formatNarration(
                        narrationScript.beats()
                ),
                narrationScript.beats().size()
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

            VisualSearchIntentPlan plan =
                    objectMapper.readValue(
                            response,
                            VisualSearchIntentPlan.class
                    );

            return validateAndNormalize(
                    narrationScript,
                    plan
            );

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "Failed to parse AI-generated visual search intent plan",
                    exception
            );
        }
    }

    private VisualSearchIntentPlan validateAndNormalize(
            NarrationScript narrationScript,
            VisualSearchIntentPlan plan
    ) {

        if (plan == null
                || plan.intents() == null) {

            throw new IllegalStateException(
                    "AI returned an empty visual search intent plan"
            );
        }

        if (plan.intents().size()
                != narrationScript.beats().size()) {

            throw new IllegalStateException(
                    "Visual search intent count must exactly match narration beat count"
            );
        }

        List<VisualSearchIntent> normalized =
                new ArrayList<>();

        for (int index = 0;
             index < narrationScript.beats().size();
             index++) {

            NarrationBeat narrationBeat =
                    narrationScript.beats().get(
                            index
                    );

            VisualSearchIntent intent =
                    plan.intents().get(
                            index
                    );

            if (intent.beatOrder()
                    != narrationBeat.order()) {

                throw new IllegalStateException(
                        "Visual search intent order must match narration beat order"
                );
            }

            if (!narrationBeat.text()
                    .equals(
                            intent.narrationText()
                    )) {

                throw new IllegalStateException(
                        "Visual search intent narration text must exactly match narration"
                );
            }

            if (isBlank(
                    intent.visualIntent()
            )) {

                throw new IllegalStateException(
                        "Visual search intent is required for beat "
                                + intent.beatOrder()
                );
            }

            List<String> queries =
                    normalizeQueries(
                            intent.searchQueries()
                    );

            if (queries.size() < 3) {

                throw new IllegalStateException(
                        "Exactly three ordered visual search queries are required for beat "
                                + intent.beatOrder()
                );
            }

            int candidateCount =
                    Math.max(
                            MIN_CANDIDATES,
                            Math.min(
                                    MAX_CANDIDATES,
                                    intent.desiredCandidateCount()
                            )
                    );

            normalized.add(
                    new VisualSearchIntent(
                            narrationBeat.order(),
                            narrationBeat.text(),
                            intent.visualIntent().trim(),
                            queries,
                            candidateCount
                    )
            );
        }

        normalized.forEach(
                intent ->
                        log.info(
                                "[VISUAL-SEARCH-INTENT] beat={}, intent='{}', queries={}, desiredCandidates={}",
                                intent.beatOrder(),
                                intent.visualIntent(),
                                intent.searchQueries(),
                                intent.desiredCandidateCount()
                        )
        );

        return new VisualSearchIntentPlan(
                List.copyOf(
                        normalized
                )
        );
    }

    private List<String> normalizeQueries(
            List<String> rawQueries
    ) {

        if (rawQueries == null) {
            return List.of();
        }

        Set<String> unique =
                new LinkedHashSet<>();

        for (String rawQuery :
                rawQueries) {

            if (rawQuery == null
                    || rawQuery.isBlank()) {

                continue;
            }

            String normalized =
                    rawQuery
                            .trim()
                            .replaceAll(
                                    "\\s+",
                                    " "
                            );

            int wordCount =
                    normalized.split(
                            "\\s+"
                    ).length;

            /*
             * These queries are intended for stock-media search engines,
             * not for image-generation prompts.
             *
             * Long sentence-like queries are intentionally rejected.
             */
            if (wordCount > 4) {

                log.warn(
                        "[VISUAL-SEARCH-INTENT] Ignoring overly long search query='{}'",
                        normalized
                );

                continue;
            }

            unique.add(
                    normalized
            );

            /*
             * Query order has semantic meaning:
             *
             * 1. specific
             * 2. broader
             * 3. broad story subject
             */
            if (unique.size() >= 3) {
                break;
            }
        }

        return List.copyOf(
                unique
        );
    }

    private String formatNarration(
            List<NarrationBeat> beats
    ) {

        return beats.stream()
                .map(
                        beat ->
                                """
                                Beat %d
                                Role: %s
                                Duration: %.2f seconds
                                Narration: %s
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

    private Map<String, Object> buildResponseSchema() {

        Map<String, Object> intentSchema =
                new HashMap<>();

        intentSchema.put(
                "type",
                "object"
        );

        intentSchema.put(
                "properties",
                Map.of(
                        "beatOrder",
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
                        "searchQueries",
                        Map.of(
                                "type",
                                "array",
                                "items",
                                Map.of(
                                        "type",
                                        "string"
                                )
                        ),
                        "desiredCandidateCount",
                        Map.of(
                                "type",
                                "integer"
                        )
                )
        );

        intentSchema.put(
                "required",
                List.of(
                        "beatOrder",
                        "narrationText",
                        "visualIntent",
                        "searchQueries",
                        "desiredCandidateCount"
                )
        );

        return Map.of(
                "type",
                "object",
                "properties",
                Map.of(
                        "intents",
                        Map.of(
                                "type",
                                "array",
                                "items",
                                intentSchema
                        )
                ),
                "required",
                List.of(
                        "intents"
                )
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