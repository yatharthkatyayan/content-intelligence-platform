package com.yatharth.contentplatform.content.generation.visual;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.content.generation.script.NarrationBeat;
import com.yatharth.contentplatform.content.generation.script.NarrationScript;
import com.yatharth.contentplatform.content.generation.story.ProvidedImageAsset;
import com.yatharth.contentplatform.content.generation.story.StoryBrief;
import com.yatharth.contentplatform.content.generation.visual.asset.VisualAssetCandidate;
import com.yatharth.contentplatform.content.generation.visual.asset.VisualAssetSearchService;
import com.yatharth.contentplatform.content.generation.visual.quality.VisualAssetEvaluation;
import com.yatharth.contentplatform.content.generation.visual.quality.VisualAssetQualityEvaluator;
import com.yatharth.contentplatform.content.generation.visual.quality.VisualAssetReviewInput;
import com.yatharth.contentplatform.content.generation.visual.search.VisualSearchIntent;
import com.yatharth.contentplatform.content.generation.visual.search.VisualSearchIntentPlan;
import com.yatharth.contentplatform.content.generation.visual.search.VisualSearchIntentPlanner;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Slf4j
@Component
@RequiredArgsConstructor
public class AIVisualBeatPlanner
        implements VisualBeatPlanner {

    private static final int RESULTS_PER_QUERY = 6;
    private static final int FALLBACK_CANDIDATE_LIMIT = 8;
    private static final int MIN_CANDIDATES_FOR_FINAL_SELECTION = 4;

    private static final double MIN_STORY_FIT_SCORE = 45;
    private static final double MIN_VISUAL_QUALITY_SCORE = 45;
    private static final double MIN_MOOD_FIT_SCORE = 45;
    private static final double MIN_RETENTION_SCORE = 40;

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;
    private final VisualAssetSearchService visualAssetSearchService;
    private final VisualSearchIntentPlanner visualSearchIntentPlanner;
    private final VisualAssetQualityEvaluator visualAssetQualityEvaluator;

    @Override
    public VisualBeatPlan plan(
            StoryBrief storyBrief,
            NarrationScript narrationScript
    ) {

        validateInput(
                storyBrief,
                narrationScript
        );

        List<BeatCandidateSet> candidateSets =
                resolveCandidateSets(
                        storyBrief,
                        narrationScript
                );

        candidateSets =
                reviewVisualQuality(
                        storyBrief,
                        narrationScript,
                        candidateSets
                );

        candidateSets =
                applySharedFallbackCandidates(
                        candidateSets
                );

        if (candidateSets.stream()
                .anyMatch(
                        set ->
                                set.candidates()
                                        .isEmpty()
                )) {

            List<Integer> missingBeats =
                    candidateSets.stream()
                            .filter(
                                    set ->
                                            set.candidates()
                                                    .isEmpty()
                            )
                            .map(
                                    BeatCandidateSet::beatOrder
                            )
                            .toList();

            throw new IllegalStateException(
                    "No suitable visual candidates found even after shared story fallback for narration beats: "
                            + missingBeats
            );
        }

        int totalCandidates =
                candidateSets.stream()
                        .mapToInt(
                                set ->
                                        set.candidates()
                                                .size()
                        )
                        .sum();

        log.info(
                "[VISUAL-PLANNER] Candidate preparation complete. beats={}, totalCandidates={}",
                candidateSets.size(),
                totalCandidates
        );

        String systemPrompt = """
                You are the visual editor for a vertical short-form video.

                You receive one narration beat at a time together with
                candidate visual assets available for that beat.

                Most candidates were found directly for that beat.
                If direct search returned nothing, the application may
                provide candidates from neighboring beats or from the
                wider story-level material pool as a fallback.

                Your job is to choose the best candidate asset for every
                narration beat.

                IMPORTANT:

                1. You may only select an asset listed under the SAME beat.

                2. A fallback asset may originally have been discovered for
                another beat in the same story. That is allowed only when
                the application has explicitly listed it under the current
                beat.

                3. Never invent asset IDs.

                4. Never invent URLs.

                5. Every candidate has already been visually inspected.
                Use its observed description and visual-editor scores.

                6. Semantic relevance is important, but do not select a
                disturbing, awkward, ugly, confusing, or off-tone image
                merely because it is slightly more literal.

                7. Prefer the best combination of:
                   - narration relevance
                   - story fit
                   - visual quality
                   - mood fit
                   - retention potential

                8. A clean, attractive story-level hero image is a better
                fallback than a technically related but visually poor image.
                Reusing the same strong image across multiple beats is allowed
                when the alternatives are weak.

                9. Prefer a visual that directly depicts the narration when
                its quality and emotional tone are appropriate.

                Example:

                Narration:
                "The pigments collect in their feathers."

                Prefer:
                - flamingo feather close-up
                - flamingo wing
                - pink flamingo plumage

                over:
                - generic flamingo landscape

                10. Visual variety matters, but never sacrifice quality,
                emotional fit, or clarity merely to avoid reuse.

                11. narrationText must exactly match the supplied narration.

                12. Preserve beat order.

                13. visualIntent should explain why the selected visual
                supports the narration.

                This version selects one primary visual per beat.

                A later creative stage may use multiple shots from the
                candidate set.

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

                selectedImageUrl and selectedImageDescription must remain
                empty strings.

                The application resolves those values from trusted
                candidate metadata.

                Return only JSON.
                """;

        String userPrompt = """
                Select visuals for this Short.

                STORY TITLE:
                %s

                TOPIC:
                %s

                NARRATION AND CANDIDATES:

                %s

                Select exactly one candidate asset for each of the %d
                narration beats.

                Return only JSON.
                """.formatted(
                nullToEmpty(
                        narrationScript.title()
                ),
                nullToEmpty(
                        storyBrief.topic()
                ),
                formatCandidateSets(
                        narrationScript,
                        candidateSets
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
                    candidateSets,
                    aiPlan
            );

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "Failed to parse AI-generated visual beat plan",
                    exception
            );
        }
    }

    private List<BeatCandidateSet> resolveCandidateSets(
            StoryBrief storyBrief,
            NarrationScript narrationScript
    ) {

        /*
         * IMAGE_FIRST/debug mode:
         * explicitly supplied images remain supported.
         */
        if (storyBrief.images() != null
                && !storyBrief.images().isEmpty()) {

            log.info(
                    "[VISUAL-PLANNER] Using {} explicitly supplied images",
                    storyBrief.images().size()
            );

            List<SelectableAsset> explicitAssets =
                    storyBrief.images()
                            .stream()
                            .map(
                                    this::toSelectableAsset
                            )
                            .toList();

            return narrationScript.beats()
                    .stream()
                    .map(
                            beat ->
                                    new BeatCandidateSet(
                                            beat.order(),
                                            beat.text(),
                                            "Select the most relevant supplied visual",
                                            explicitAssets
                                    )
                    )
                    .toList();
        }

        log.info(
                "[VISUAL-PLANNER] No images supplied. Creating visual search intents."
        );

        VisualSearchIntentPlan intentPlan =
                visualSearchIntentPlanner.plan(
                        storyBrief,
                        narrationScript
                );

        Map<Integer, VisualSearchIntent> intentsByBeat =
                intentPlan.intents()
                        .stream()
                        .collect(
                                Collectors.toMap(
                                        VisualSearchIntent::beatOrder,
                                        intent ->
                                                intent
                                )
                        );

        List<BeatCandidateSet> result =
                new ArrayList<>();

        for (NarrationBeat narrationBeat :
                narrationScript.beats()) {

            VisualSearchIntent intent =
                    intentsByBeat.get(
                            narrationBeat.order()
                    );

            if (intent == null) {

                throw new IllegalStateException(
                        "Missing visual search intent for narration beat "
                                + narrationBeat.order()
                );
            }

            List<SelectableAsset> candidates =
                    searchIntentCandidates(
                            intent
                    );

            log.info(
                    "[VISUAL-PLANNER] beat={}, visualIntent='{}', queries={}, candidates={}",
                    narrationBeat.order(),
                    intent.visualIntent(),
                    intent.searchQueries(),
                    candidates.size()
            );

            result.add(
                    new BeatCandidateSet(
                            narrationBeat.order(),
                            narrationBeat.text(),
                            intent.visualIntent(),
                            candidates
                    )
            );
        }

        return List.copyOf(
                result
        );
    }

    private List<SelectableAsset> searchIntentCandidates(
            VisualSearchIntent intent
    ) {

        Map<String, SelectableAsset> unique =
                new LinkedHashMap<>();

        for (String searchQuery :
                intent.searchQueries()) {

            List<VisualAssetCandidate> results =
                    visualAssetSearchService
                            .searchCandidates(
                                    searchQuery,
                                    RESULTS_PER_QUERY
                            );

            log.info(
                    "[VISUAL-PLANNER] beat={}, query='{}', candidates={}",
                    intent.beatOrder(),
                    searchQuery,
                    results.size()
            );

            for (VisualAssetCandidate candidate :
                    results) {

                unique.putIfAbsent(
                        candidate.url(),
                        toSelectableAsset(
                                candidate
                        )
                );

                if (unique.size()
                        >= intent.desiredCandidateCount()) {
                    break;
                }
            }

            if (unique.size()
                    >= intent.desiredCandidateCount()) {

                log.info(
                        "[VISUAL-PLANNER] beat={} candidate target reached. Skipping broader queries. candidates={}",
                        intent.beatOrder(),
                        unique.size()
                );

                break;
            }
        }

        return List.copyOf(
                unique.values()
        );
    }

    private List<BeatCandidateSet> reviewVisualQuality(
            StoryBrief storyBrief,
            NarrationScript narrationScript,
            List<BeatCandidateSet> candidateSets
    ) {

        List<VisualAssetReviewInput> reviewInputs =
                candidateSets.stream()
                        .flatMap(
                                set ->
                                        set.candidates()
                                                .stream()
                        )
                        .filter(
                                candidate ->
                                        !"USER_PROVIDED".equals(
                                                candidate.provider()
                                        )
                        )
                        .collect(
                                Collectors.toMap(
                                        SelectableAsset::assetId,
                                        candidate ->
                                                new VisualAssetReviewInput(
                                                        candidate.assetId(),
                                                        firstNonBlank(
                                                                candidate.thumbnailUrl(),
                                                                candidate.url()
                                                        ),
                                                        candidate.description(),
                                                        candidate.provider()
                                                ),
                                        (first, second) -> first,
                                        LinkedHashMap::new
                                )
                        )
                        .values()
                        .stream()
                        .toList();

        if (reviewInputs.isEmpty()) {
            return candidateSets;
        }

        log.info(
                "[VISUAL-QUALITY] Reviewing {} unique candidate images before visual selection",
                reviewInputs.size()
        );

        Map<String, VisualAssetEvaluation> evaluations =
                visualAssetQualityEvaluator.evaluate(
                        storyBrief,
                        narrationScript,
                        reviewInputs
                );

        List<BeatCandidateSet> reviewed =
                new ArrayList<>();

        for (BeatCandidateSet candidateSet : candidateSets) {

            List<SelectableAsset> approved =
                    new ArrayList<>();

            for (SelectableAsset candidate :
                    candidateSet.candidates()) {

                if ("USER_PROVIDED".equals(
                        candidate.provider()
                )) {
                    approved.add(candidate);
                    continue;
                }

                VisualAssetEvaluation evaluation =
                        evaluations.get(
                                candidate.assetId()
                        );

                if (evaluation == null) {
                    log.warn(
                            "[VISUAL-QUALITY] assetId={} has no evaluation. Excluding from automatic selection.",
                            candidate.assetId()
                    );
                    continue;
                }

                if (!passesQualityGate(evaluation)) {
                    log.info(
                            "[VISUAL-QUALITY] Excluding assetId={} from beat={}. storyFit={}, quality={}, moodFit={}, retention={}, offTone={}, reason='{}'",
                            candidate.assetId(),
                            candidateSet.beatOrder(),
                            Math.round(evaluation.storyFitScore()),
                            Math.round(evaluation.visualQualityScore()),
                            Math.round(evaluation.moodFitScore()),
                            Math.round(evaluation.retentionPotentialScore()),
                            evaluation.unsettlingOrOffTone(),
                            nullToEmpty(
                                    evaluation.rejectionReason()
                            )
                    );
                    continue;
                }

                approved.add(
                        new SelectableAsset(
                                candidate.assetId(),
                                candidate.url(),
                                candidate.thumbnailUrl(),
                                firstNonBlank(
                                        evaluation.observedDescription(),
                                        candidate.description()
                                ),
                                candidate.provider(),
                                evaluation.storyFitScore(),
                                evaluation.visualQualityScore(),
                                evaluation.moodFitScore(),
                                evaluation.retentionPotentialScore()
                        )
                );
            }

            approved.sort(
                    Comparator.comparingDouble(
                                    SelectableAsset::overallQualityScore
                            )
                            .reversed()
            );

            log.info(
                    "[VISUAL-QUALITY] beat={} candidatesBefore={}, candidatesAfterQualityGate={}",
                    candidateSet.beatOrder(),
                    candidateSet.candidates().size(),
                    approved.size()
            );

            reviewed.add(
                    new BeatCandidateSet(
                            candidateSet.beatOrder(),
                            candidateSet.narrationText(),
                            candidateSet.visualIntent(),
                            List.copyOf(approved)
                    )
            );
        }

        return List.copyOf(reviewed);
    }

    private boolean passesQualityGate(
            VisualAssetEvaluation evaluation
    ) {
        return evaluation.approvedForUse()
                && !evaluation.unsettlingOrOffTone()
                && evaluation.storyFitScore()
                >= MIN_STORY_FIT_SCORE
                && evaluation.visualQualityScore()
                >= MIN_VISUAL_QUALITY_SCORE
                && evaluation.moodFitScore()
                >= MIN_MOOD_FIT_SCORE
                && evaluation.retentionPotentialScore()
                >= MIN_RETENTION_SCORE;
    }

    private List<BeatCandidateSet> applySharedFallbackCandidates(
            List<BeatCandidateSet> candidateSets
    ) {

        Map<String, SelectableAsset> storyPoolByUrl =
                new LinkedHashMap<>();

        for (BeatCandidateSet candidateSet :
                candidateSets) {

            for (SelectableAsset candidate :
                    candidateSet.candidates()) {

                storyPoolByUrl.putIfAbsent(
                        candidate.url(),
                        candidate
                );
            }
        }

        if (storyPoolByUrl.isEmpty()) {

            log.warn(
                    "[VISUAL-PLANNER] Shared story fallback unavailable because no candidate passed visual quality review"
            );

            return candidateSets;
        }

        List<SelectableAsset> rankedStoryPool =
                storyPoolByUrl.values()
                        .stream()
                        .sorted(
                                Comparator.comparingDouble(
                                                SelectableAsset::overallQualityScore
                                        )
                                        .reversed()
                        )
                        .toList();

        SelectableAsset heroAsset =
                rankedStoryPool.getFirst();

        log.info(
                "[VISUAL-PLANNER] Story hero fallback assetId={}, score={}, observed='{}'",
                heroAsset.assetId(),
                Math.round(
                        heroAsset.overallQualityScore()
                ),
                heroAsset.description()
        );

        List<BeatCandidateSet> resolved =
                new ArrayList<>();

        for (BeatCandidateSet current :
                candidateSets) {

            Map<String, SelectableAsset> enriched =
                    new LinkedHashMap<>();

            for (SelectableAsset directCandidate :
                    current.candidates()) {

                enriched.putIfAbsent(
                        directCandidate.url(),
                        directCandidate
                );
            }

            int directCount =
                    enriched.size();

            if (enriched.size()
                    < MIN_CANDIDATES_FOR_FINAL_SELECTION) {

                addFallbackCandidates(
                        enriched,
                        rankedStoryPool
                );
            }

            List<SelectableAsset> finalCandidates =
                    List.copyOf(
                            enriched.values()
                    );

            if (directCount == 0) {
                log.warn(
                        "[VISUAL-PLANNER] beat={} has no approved direct image. Using quality-ranked story fallback candidates={}",
                        current.beatOrder(),
                        finalCandidates.size()
                );
            } else if (finalCandidates.size()
                    > directCount) {
                log.info(
                        "[VISUAL-PLANNER] beat={} supplemented directCandidates={} with quality-ranked story candidates. finalCandidates={}",
                        current.beatOrder(),
                        directCount,
                        finalCandidates.size()
                );
            }

            resolved.add(
                    new BeatCandidateSet(
                            current.beatOrder(),
                            current.narrationText(),
                            current.visualIntent(),
                            finalCandidates
                    )
            );
        }

        return List.copyOf(resolved);
    }

    private void addFallbackCandidates(
            Map<String, SelectableAsset> destination,
            List<SelectableAsset> candidates
    ) {

        for (SelectableAsset candidate :
                candidates) {

            if (destination.size()
                    >= FALLBACK_CANDIDATE_LIMIT) {
                return;
            }

            destination.putIfAbsent(
                    candidate.url(),
                    candidate
            );
        }
    }

    private VisualBeatPlan validateAndResolveAssets(
            NarrationScript narrationScript,
            List<BeatCandidateSet> candidateSets,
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

        Map<Integer, BeatCandidateSet> candidateSetByBeat =
                candidateSets.stream()
                        .collect(
                                Collectors.toMap(
                                        BeatCandidateSet::beatOrder,
                                        set ->
                                                set
                                )
                        );

        List<VisualBeat> resolved =
                new ArrayList<>();

        for (int index = 0;
             index < aiPlan.beats().size();
             index++) {

            VisualBeat aiBeat =
                    aiPlan.beats().get(
                            index
                    );

            NarrationBeat narrationBeat =
                    narrationScript.beats()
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

            BeatCandidateSet candidateSet =
                    candidateSetByBeat.get(
                            aiBeat.order()
                    );

            if (candidateSet == null) {

                throw new IllegalStateException(
                        "No candidate set exists for visual beat "
                                + aiBeat.order()
                );
            }

            SelectableAsset selected =
                    candidateSet.candidates()
                            .stream()
                            .filter(
                                    candidate ->
                                            candidate.assetId()
                                                    .equals(
                                                            aiBeat.selectedImageAssetId()
                                                    )
                            )
                            .findFirst()
                            .orElseThrow(
                                    () ->
                                            new IllegalStateException(
                                                    "AI selected asset ID that was not offered for beat "
                                                            + aiBeat.order()
                                                            + ": "
                                                            + aiBeat.selectedImageAssetId()
                                            )
                            );

            resolved.add(
                    new VisualBeat(
                            narrationBeat.order(),
                            narrationBeat.text(),
                            aiBeat.visualIntent(),
                            selected.assetId(),
                            selected.url(),
                            selected.description(),
                            narrationBeat
                                    .estimatedDurationSeconds()
                    )
            );

            log.info(
                    "[VISUAL-PLANNER] beat={} selected assetId={}, provider={}, description='{}'",
                    narrationBeat.order(),
                    selected.assetId(),
                    selected.provider(),
                    selected.description()
            );
        }

        return new VisualBeatPlan(
                List.copyOf(
                        resolved
                )
        );
    }

    private String formatCandidateSets(
            NarrationScript narrationScript,
            List<BeatCandidateSet> candidateSets
    ) {

        Map<Integer, NarrationBeat> narrationByOrder =
                narrationScript.beats()
                        .stream()
                        .collect(
                                Collectors.toMap(
                                        NarrationBeat::order,
                                        beat ->
                                                beat
                                )
                        );

        return candidateSets.stream()
                .map(
                        set -> {

                            NarrationBeat beat =
                                    narrationByOrder.get(
                                            set.beatOrder()
                                    );

                            String candidates =
                                    set.candidates()
                                            .stream()
                                            .map(
                                                    candidate ->
                                                            """
                                                            Asset ID: %s
                                                            Provider: %s
                                                            Observed visual: %s
                                                            Story fit: %.0f/100
                                                            Visual quality: %.0f/100
                                                            Mood fit: %.0f/100
                                                            Retention potential: %.0f/100
                                                            """.formatted(
                                                                    candidate.assetId(),
                                                                    candidate.provider(),
                                                                    nullToEmpty(
                                                                            candidate.description()
                                                                    ),
                                                                    candidate.storyFitScore(),
                                                                    candidate.visualQualityScore(),
                                                                    candidate.moodFitScore(),
                                                                    candidate.retentionPotentialScore()
                                                            ).trim()
                                            )
                                            .collect(
                                                    Collectors.joining(
                                                            "\n\n"
                                                    )
                                            );

                            return """
                                    BEAT %d

                                    Narration:
                                    %s

                                    Search visual intent:
                                    %s

                                    Duration:
                                    %.2f seconds

                                    Candidate assets:

                                    %s
                                    """.formatted(
                                    set.beatOrder(),
                                    set.narrationText(),
                                    set.visualIntent(),
                                    beat.estimatedDurationSeconds(),
                                    candidates
                            ).trim();
                        }
                )
                .collect(
                        Collectors.joining(
                                "\n\n============================\n\n"
                        )
                );
    }

    private SelectableAsset toSelectableAsset(
            VisualAssetCandidate candidate
    ) {

        return new SelectableAsset(
                candidate.assetId(),
                candidate.url(),
                candidate.thumbnailUrl(),
                candidate.description(),
                candidate.sourceType() != null
                        ? candidate.sourceType().name()
                        : "UNKNOWN",
                0,
                0,
                0,
                0
        );
    }

    private SelectableAsset toSelectableAsset(
            ProvidedImageAsset image
    ) {

        return new SelectableAsset(
                image.assetId(),
                image.url(),
                image.url(),
                image.description(),
                "USER_PROVIDED",
                100,
                100,
                100,
                100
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

    private String firstNonBlank(
            String first,
            String second
    ) {

        if (first != null
                && !first.isBlank()) {
            return first;
        }

        return second == null
                ? ""
                : second;
    }

    private String nullToEmpty(
            String value
    ) {

        return value == null
                ? ""
                : value;
    }

    private record BeatCandidateSet(
            int beatOrder,
            String narrationText,
            String visualIntent,
            List<SelectableAsset> candidates
    ) {
    }

    private record SelectableAsset(
            String assetId,
            String url,
            String thumbnailUrl,
            String description,
            String provider,
            double storyFitScore,
            double visualQualityScore,
            double moodFitScore,
            double retentionPotentialScore
    ) {

        private double overallQualityScore() {
            return storyFitScore * 0.35
                    + visualQualityScore * 0.25
                    + moodFitScore * 0.25
                    + retentionPotentialScore * 0.15;
        }
    }
}