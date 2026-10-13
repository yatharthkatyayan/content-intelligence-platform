package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.ai.AiImageInput;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialMaterializer;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialSegmentService;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission;
import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScriptWriter;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterialization;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterializer;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlanner;
import com.yatharth.contentplatform.content.anime.moment.creative.AnimeMomentHookCreativeDirector;
import com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeTimeline;
import com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeTimelineMaterializer;
import com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativePlanMaterialization;
import com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeSelectionResult;
import com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanMaterialization;
import com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanMaterializer;
import com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanResponse;
import com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanService;
import com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanSubmission;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.moment.CandidateMomentFinder;
import com.yatharth.contentplatform.content.moment.CandidateMomentResult;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.moment.render.AnimeCreativePlanNormalizer;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequestFactory;
import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.content.moment.render.VideoShotEdit;
import com.yatharth.contentplatform.content.moment.render.SourceVideoReactionInsert;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategist;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.AnimeEndingStyle;
import com.yatharth.contentplatform.source.anime.AnimeRetentionStyle;
import com.yatharth.contentplatform.source.anime.AnimeShortMode;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptCacheService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.anime.video.AnimeEpisodeVideoAnalysisService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import lombok.extern.slf4j.Slf4j;

import java.util.Comparator;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Set;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeMomentHookPipelineService {

    // Anime creator narration only; original PLAY_SOURCE audio remains natural 1.0x.
    // Match the source119 measured P05 worker proof and established anime policy.
    static final double MOMENT_HOOK_NARRATION_PLAYBACK_RATE = 1.5;

    private static final double TRANSCRIPT_DUPLICATE_SCAN_BACK_SECONDS = 0.75;
    private static final double TRANSCRIPT_DUPLICATE_START_TOLERANCE_SECONDS = 0.20;
    private static final double TRANSCRIPT_DUPLICATE_END_TOLERANCE_SECONDS = 0.25;
    private static final double MIN_SOURCE_DIALOGUE_CONFIDENCE = 0.10;

    private static final AnimeMomentHookEditorialCreativeTimelineMaterializer
            EDITORIAL_CREATIVE_TIMELINE_MATERIALIZER =
            new AnimeMomentHookEditorialCreativeTimelineMaterializer();

    private static final AnimeMomentHookFinalEditorialPlanMaterializer
            FINAL_EDITORIAL_PLAN_MATERIALIZER =
            new AnimeMomentHookFinalEditorialPlanMaterializer();

    private final SourceContentRepository sourceContentRepository;

    private final SourceSegmentationService sourceSegmentationService;

    private final CandidateMomentFinder candidateMomentFinder;

    /*
     * We intentionally reuse the existing strategist for this iteration.
     *
     * The current strategy output is already anime-aware and substantially
     * improved. We will extract it into an anime-only strategist after the
     * story-compression Moment Hook render is validated.
     */
    private final MomentStoryStrategist momentStoryStrategist;

    private final AnimeMomentHookStoryPlanner animeMomentHookStoryPlanner;

    private final AnimeMomentHookScriptWriter animeMomentHookScriptWriter;

    private final AnimeMomentHookCreativeDirector animeMomentHookCreativeDirector;

    private final CreativeRenderRequestFactory creativeRenderRequestFactory;

    private final AnimeCreativePlanNormalizer animeCreativePlanNormalizer;

    private final AnimeDubTranscriptCacheService animeDubTranscriptCacheService;

    private final LocalAnimeMediaClient localAnimeMediaClient;

    private final AnimeEpisodeVideoAnalysisService animeEpisodeVideoAnalysisService;

    private final AnimeMomentHookEditorialMaterializer editorialMaterializer;

    private final AnimeMomentHookEditorialScriptMaterializer editorialScriptMaterializer;

    private final AnimeMomentHookFinalEditorialPlanService finalEditorialPlanService;

    private final AnimeMomentHookEditorialSegmentService editorialSegmentService;

    public AnimeMomentHookPlanResponse createPlan(
            Long sourceContentId
    ) {

        SourceContent sourceContent =
                getSourceContent(sourceContentId);

        validateAnimeSource(sourceContent);

        List<SourceSegment> episodeSegments =
                loadEpisodeSegments(sourceContentId);

        List<AnimeMomentHookCandidateDefinition> definitions =
                discoverCandidateDefinitions(
                        sourceContentId,
                        sourceContent,
                        episodeSegments
                );

        List<CandidateMoment> candidates = definitions.stream()
                .map(AnimeMomentHookCandidateDefinition::candidate)
                .toList();

        AnimeMomentHookCandidateDefinition selectedDefinition;
        CandidateMoment selectedCandidate;
        MomentStoryStrategy strategy;

        if (editorialMaterializer.usesExternalEditorial()) {
            selectedDefinition = definitions.stream()
                    .min(Comparator.comparingInt(
                            AnimeMomentHookCandidateDefinition::sourceOrder
                    ))
                    .orElseThrow(() -> new IllegalStateException(
                            "No external editorial candidate is available"
                    ));

            selectedCandidate = selectedDefinition.candidate();
            strategy = editorialStrategy(selectedDefinition);
        } else {
            strategy =
                    momentStoryStrategist.strategize(
                            sourceContent,
                            episodeSegments,
                            candidates,
                            AnimeShortMode.MOMENT_HOOK.name()
                    );

            validateStrategy(strategy);

            selectedCandidate =
                    resolveSelectedCandidate(
                            candidates,
                            strategy
                    );

            selectedDefinition =
                    definitionForCandidate(
                            definitions,
                            selectedCandidate
                    );
        }

        validateStrategy(strategy);

        return buildPlan(
                sourceContentId,
                sourceContent,
                episodeSegments,
                candidates,
                selectedCandidate,
                strategy,
                selectedDefinition.storyPlan(),
                selectedDefinition
        );
    }

    public List<CandidateMoment> discoverCandidates(
            Long sourceContentId
    ) {
        return discoverCandidateDefinitions(sourceContentId)
                .stream()
                .map(AnimeMomentHookCandidateDefinition::candidate)
                .toList();
    }

    public List<AnimeMomentHookCandidateDefinition> discoverCandidateDefinitions(
            Long sourceContentId
    ) {
        SourceContent sourceContent =
                getSourceContent(sourceContentId);

        validateAnimeSource(sourceContent);

        List<SourceSegment> episodeSegments =
                loadEpisodeSegments(sourceContentId);

        return discoverCandidateDefinitions(
                sourceContentId,
                sourceContent,
                episodeSegments
        );
    }

    public AnimeMomentHookPlanResponse createPlanForCandidate(
            Long sourceContentId,
            CandidateMoment candidate
    ) {
        if (candidate == null
                || candidate.segmentIds() == null
                || candidate.segmentIds().isEmpty()) {
            throw new IllegalArgumentException(
                    "Anime Moment Hook candidate with segment IDs is required"
            );
        }

        if (editorialMaterializer.usesExternalEditorial()) {
            AnimeMomentHookCandidateDefinition definition =
                    discoverCandidateDefinitions(sourceContentId)
                            .stream()
                            .filter(value ->
                                    sameCandidate(
                                            value.candidate(),
                                            candidate
                                    ))
                            .findFirst()
                            .orElseThrow(() -> new IllegalArgumentException(
                                    "Candidate does not belong to the current external editorial package"
                            ));

            return createPlanForCandidateDefinition(
                    sourceContentId,
                    definition
            );
        }

        return createPlanForCandidateDefinition(
                sourceContentId,
                AnimeMomentHookCandidateDefinition.legacy(
                        0,
                        candidate
                )
        );
    }

    public AnimeMomentHookPlanResponse createPlanForCandidateDefinition(
            Long sourceContentId,
            AnimeMomentHookCandidateDefinition definition
    ) {
        if (definition == null
                || definition.candidate() == null
                || definition.candidate().segmentIds() == null
                || definition.candidate().segmentIds().isEmpty()) {
            throw new IllegalArgumentException(
                    "Anime Moment Hook candidate definition with segment IDs is required"
            );
        }

        SourceContent sourceContent =
                getSourceContent(sourceContentId);

        validateAnimeSource(sourceContent);

        List<SourceSegment> episodeSegments =
                loadEpisodeSegments(sourceContentId);

        CandidateMoment candidate = definition.candidate();
        List<CandidateMoment> candidateOnly = List.of(candidate);

        MomentStoryStrategy strategy =
                strategyForCandidateDefinition(
                        sourceContent,
                        episodeSegments,
                        definition
                );

        validateStrategy(strategy);

        return buildPlan(
                sourceContentId,
                sourceContent,
                episodeSegments,
                candidateOnly,
                candidate,
                strategy,
                definition.storyPlan(),
                definition
        );
    }

    public List<AnimeMomentHookEditorialScriptMaterialization> materializeEditorialScripts(
            Long sourceContentId
    ) {
        if (!editorialMaterializer.usesExternalEditorial()) {
            throw new IllegalStateException(
                    "Persisted Moment Hook editorial scripts are authoritative only in EXTERNAL intelligence mode"
            );
        }

        return discoverCandidateDefinitions(sourceContentId)
                .stream()
                .map(definition ->
                        editorialScriptMaterializer.materialize(
                                sourceContentId,
                                definition
                        )
                )
                .toList();
    }

    public List<AnimeMomentHookEditorialCreativeTimeline> materializeEditorialCreativeTimelines(
            Long sourceContentId
    ) {
        if (!editorialMaterializer.usesExternalEditorial()) {
            throw new IllegalStateException(
                    "Persisted Moment Hook editorial creative timelines are authoritative only in EXTERNAL intelligence mode"
            );
        }

        SourceContent sourceContent = getSourceContent(sourceContentId);
        validateAnimeSource(sourceContent);

        List<SourceSegment> episodeSegments = loadEpisodeSegments(sourceContentId);

        return discoverCandidateDefinitions(
                sourceContentId,
                sourceContent,
                episodeSegments
        ).stream()
                .map(definition -> {
                    AnimeMomentHookEditorialScriptMaterialization script =
                            editorialScriptMaterializer.materialize(
                                    sourceContentId,
                                    definition
                            );

                    return EDITORIAL_CREATIVE_TIMELINE_MATERIALIZER.materialize(
                            definition,
                            script,
                            episodeSegments
                    );
                })
                .toList();
    }


    public List<AnimeMomentHookEditorialCreativePlanMaterialization> materializeEditorialCreativePlans(
            Long sourceContentId
    ) {
        EditorialCreativePlanContext context =
                editorialCreativePlanContext(sourceContentId);

        return context.definitions().stream()
                .map(definition -> materializeEditorialCreativePlan(
                        sourceContentId,
                        context.sourceContent(),
                        context.episodeSegments(),
                        definition
                ))
                .toList();
    }

    public AnimeMomentHookEditorialCreativePlanMaterialization materializeEditorialCreativePlan(
            Long sourceContentId,
            String candidateKey
    ) {
        if (candidateKey == null || candidateKey.isBlank()) {
            throw new IllegalArgumentException(
                    "Anime Moment Hook candidate key is required"
            );
        }

        EditorialCreativePlanContext context =
                editorialCreativePlanContext(sourceContentId);

        AnimeMomentHookCandidateDefinition definition =
                context.definitions().stream()
                        .filter(candidate -> candidateKey.equals(candidate.candidateKey()))
                        .findFirst()
                        .orElseThrow(() -> new ResourceNotFoundException(
                                "Anime Moment Hook candidate not found: " + candidateKey
                        ));

        return materializeEditorialCreativePlan(
                sourceContentId,
                context.sourceContent(),
                context.episodeSegments(),
                definition
        );
    }

    private EditorialCreativePlanContext editorialCreativePlanContext(
            Long sourceContentId
    ) {
        if (!editorialMaterializer.usesExternalEditorial()) {
            throw new IllegalStateException(
                    "Persisted Moment Hook editorial creative plans are authoritative only in EXTERNAL intelligence mode"
            );
        }

        SourceContent sourceContent = getSourceContent(sourceContentId);
        validateAnimeSource(sourceContent);

        List<SourceSegment> episodeSegments = loadEpisodeSegments(sourceContentId);
        List<AnimeMomentHookCandidateDefinition> definitions =
                discoverCandidateDefinitions(
                        sourceContentId,
                        sourceContent,
                        episodeSegments
                );

        return new EditorialCreativePlanContext(
                sourceContent,
                episodeSegments,
                definitions
        );
    }

    private AnimeMomentHookEditorialCreativePlanMaterialization materializeEditorialCreativePlan(
            Long sourceContentId,
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            AnimeMomentHookCandidateDefinition definition
    ) {
        MomentStoryStrategy strategy = editorialStrategy(definition);
        AnimeMomentHookStoryPlan storyPlan = definition.storyPlan();
        List<SourceSegment> selectedSegments =
                selectStoryRangeSegments(episodeSegments, storyPlan);

        AnimeMomentHookEditorialScriptMaterialization scriptMaterialization =
                editorialScriptMaterializer.materialize(
                        sourceContentId,
                        definition
                );

        AnimeMomentHookEditorialCreativeTimeline timeline =
                EDITORIAL_CREATIVE_TIMELINE_MATERIALIZER.materialize(
                        definition,
                        scriptMaterialization,
                        episodeSegments
                );

        List<AiImageInput> visualContextImages =
                loadVisualContextImages(
                        sourceContent,
                        selectedSegments
                );

        AnimeMomentHookEditorialCreativeSelectionResult selectionResult =
                animeMomentHookCreativeDirector.directEditorialTimeline(
                        sourceContent,
                        selectedSegments,
                        strategy,
                        scriptMaterialization.script(),
                        storyPlan,
                        timeline,
                        visualContextImages
                );

        return new AnimeMomentHookEditorialCreativePlanMaterialization(
                definition.sourceOrder(),
                definition.candidateKey(),
                definition.sourceFingerprint(),
                definition.contextFingerprint(),
                scriptMaterialization.editorialPackageVersion(),
                scriptMaterialization.scriptVersion(),
                definition.model(),
                scriptMaterialization.targetShortSeconds(),
                timeline,
                selectionResult.selection(),
                selectionResult.creativePlan()
        );
    }

    /**
     * GPT-owned final editorial preview. This path never calls AiClient/Gemini; it
     * materializes the exact persisted external final plan that production will use.
     */
    public AnimeMomentHookFinalEditorialPlanMaterialization materializeFinalEditorialPlan(
            Long sourceContentId,
            String candidateKey
    ) {
        if (!editorialMaterializer.usesExternalEditorial()) {
            throw new IllegalStateException(
                    "Final GPT editorial plans are authoritative only in EXTERNAL intelligence mode"
            );
        }
        if (candidateKey == null || candidateKey.isBlank()) {
            throw new IllegalArgumentException(
                    "Anime Moment Hook candidate key is required"
            );
        }

        // Resolve the current candidate first so stale/unknown keys fail before plan lookup.
        discoverCandidateDefinitions(sourceContentId).stream()
                .filter(candidate -> candidateKey.equals(candidate.candidateKey()))
                .findFirst()
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Anime Moment Hook candidate not found: " + candidateKey
                ));

        List<SourceSegment> episodeSegments = loadEpisodeSegments(sourceContentId);
        AnimeMomentHookFinalEditorialPlanResponse persisted =
                finalEditorialPlanService.getCurrent(sourceContentId, candidateKey);

        return FINAL_EDITORIAL_PLAN_MATERIALIZER.materialize(
                persisted,
                episodeSegments
        );
    }

    private record EditorialCreativePlanContext(
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            List<AnimeMomentHookCandidateDefinition> definitions
    ) {
    }

    private List<AnimeMomentHookCandidateDefinition> discoverCandidateDefinitions(
            Long sourceContentId,
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments
    ) {
        if (editorialMaterializer.usesExternalEditorial()) {
            List<AnimeMomentHookCandidateDefinition> definitions =
                    editorialMaterializer.materialize(
                            sourceContentId,
                            episodeSegments
                    );

            log.info(
                    "[ANIME-MOMENT-HOOK] Using persisted external editorial candidates. sourceContentId={}, candidates={}",
                    sourceContentId,
                    definitions.size()
            );

            return definitions;
        }

        List<CandidateMoment> candidates =
                findLegacyCandidates(
                        sourceContent,
                        episodeSegments
                );

        List<AnimeMomentHookCandidateDefinition> definitions =
                new ArrayList<>();

        for (int index = 0; index < candidates.size(); index++) {
            definitions.add(
                    AnimeMomentHookCandidateDefinition.legacy(
                            index,
                            candidates.get(index)
                    )
            );
        }

        return List.copyOf(definitions);
    }

    private AnimeMomentHookCandidateDefinition definitionForCandidate(
            List<AnimeMomentHookCandidateDefinition> definitions,
            CandidateMoment selectedCandidate
    ) {
        return definitions.stream()
                .filter(definition ->
                        sameCandidate(
                                definition.candidate(),
                                selectedCandidate
                        ))
                .findFirst()
                .orElseThrow(() -> new IllegalStateException(
                        "Unable to resolve selected anime candidate definition"
                ));
    }

    private boolean sameCandidate(
            CandidateMoment left,
            CandidateMoment right
    ) {
        if (left == null
                || right == null
                || left.segmentIds() == null
                || right.segmentIds() == null) {
            return false;
        }

        return Set.copyOf(left.segmentIds())
                .equals(Set.copyOf(right.segmentIds()));
    }

    MomentStoryStrategy strategyForCandidateDefinition(
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            AnimeMomentHookCandidateDefinition definition
    ) {
        if (definition.externalEditorial()) {
            return editorialStrategy(definition);
        }

        return momentStoryStrategist.strategize(
                sourceContent,
                episodeSegments,
                List.of(definition.candidate()),
                AnimeShortMode.MOMENT_HOOK.name()
        );
    }

    private MomentStoryStrategy editorialStrategy(
            AnimeMomentHookCandidateDefinition definition
    ) {
        if (definition == null || !definition.externalEditorial()) {
            throw new IllegalArgumentException(
                    "External editorial candidate definition is required"
            );
        }

        AnimeMomentHookEditorialPackageSubmission.Candidate editorial =
                definition.editorialCandidate();

        List<String> editorialBeats = editorial.anchors()
                .stream()
                .map(AnimeMomentHookEditorialPackageSubmission.Anchor::description)
                .toList();

        AnimeMomentHookEditorialPackageSubmission.Anchor finalAnchor =
                editorial.anchors().getLast();

        return new MomentStoryStrategy(
                AnimeShortMode.MOMENT_HOOK.name(),
                0,
                definition.candidate().segmentIds(),
                editorial.storySummary(),
                editorial.hook(),
                editorialBeats,
                editorial.editorialAngle() + ": " + editorial.whyThisWorks(),
                null,
                editorialRetentionStyle(editorial),
                editorialEndingStyle(finalAnchor),
                editorial.storySummary(),
                "End on the final protected source anchor: "
                        + finalAnchor.description()
        );
    }

    private String editorialRetentionStyle(
            AnimeMomentHookEditorialPackageSubmission.Candidate editorial
    ) {
        String editorialAngle = editorial.editorialAngle();
        if (editorialAngle == null || editorialAngle.isBlank()) {
            throw new IllegalStateException(
                    "External editorial candidate requires editorialAngle"
            );
        }

        // Backwards compatibility: older external packages sometimes used
        // editorialAngle as the machine-readable AnimeRetentionStyle itself.
        try {
            return AnimeRetentionStyle.valueOf(
                    editorialAngle.trim().toUpperCase(Locale.ROOT)
            ).name();
        } catch (IllegalArgumentException ignored) {
            // Current GPT packages deliberately use editorialAngle as descriptive
            // editorial prose. Do not reject that prose or force it into an enum.
        }

        if (editorial.anchors() == null || editorial.anchors().isEmpty()) {
            throw new IllegalStateException(
                    "External editorial candidate requires at least one anchor"
            );
        }

        String finalRole = editorial.anchors()
                .getLast()
                .role();
        String normalizedRole = finalRole == null
                ? ""
                : finalRole.trim().toUpperCase(Locale.ROOT);

        String retentionStyle = switch (normalizedRole) {
            case "ACTION", "PAYOFF" -> AnimeRetentionStyle.HYPE.name();
            case "REVEAL", "REVERSAL" -> AnimeRetentionStyle.REVEAL.name();
            case "REACTION" -> AnimeRetentionStyle.CHARACTER.name();
            case "CLIFFHANGER", "SETUP", "EXPLANATION" ->
                    AnimeRetentionStyle.MYSTERY.name();
            default -> throw new IllegalStateException(
                    "Unsupported external anime final anchor role for retention style: "
                            + finalRole
            );
        };

        log.debug(
                "[ANIME-MOMENT-HOOK] Derived legacy retentionStyle from final anchor role. "
                        + "candidateKey={}, finalRole={}, retentionStyle={}",
                editorial.candidateKey(),
                finalRole,
                retentionStyle
        );

        return retentionStyle;
    }

    private String editorialEndingStyle(
            AnimeMomentHookEditorialPackageSubmission.Anchor finalAnchor
    ) {
        String role = finalAnchor.role() == null
                ? ""
                : finalAnchor.role().trim().toUpperCase(Locale.ROOT);

        return switch (role) {
            case "CLIFFHANGER" -> AnimeEndingStyle.CLIFFHANGER.name();
            case "REACTION" -> AnimeEndingStyle.CHARACTER_TAKE.name();
            case "REVEAL" -> AnimeEndingStyle.HIDDEN_DETAIL.name();
            default -> AnimeEndingStyle.PAYOFF_LINE.name();
        };
    }

    private List<SourceSegment> loadEpisodeSegments(
            Long sourceContentId
    ) {
        List<SourceSegment> episodeSegments;

        if (editorialMaterializer.usesExternalEditorial()
                && editorialSegmentService != null) {
            SourceContent sourceContent = getSourceContent(sourceContentId);
            episodeSegments =
                    editorialSegmentService.ensureVerifiedDialogueSegments(
                            sourceContent
                    );
        } else {
            episodeSegments =
                    sourceSegmentationService.segment(
                            sourceContentId
                    );
        }

        if (episodeSegments.isEmpty()) {
            throw new IllegalStateException(
                    "Anime episode does not contain transcript segments"
            );
        }

        return episodeSegments;
    }

    private List<CandidateMoment> findLegacyCandidates(
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments
    ) {
        CandidateMomentResult candidateResult =
                candidateMomentFinder.find(
                        sourceContent,
                        episodeSegments
                );

        if (candidateResult == null
                || candidateResult.candidates() == null
                || candidateResult.candidates().isEmpty()) {
            throw new IllegalStateException(
                    "No anime candidate moments were generated"
            );
        }

        return List.copyOf(candidateResult.candidates());
    }

    AnimeMomentHookStoryPlan resolveStoryPlan(
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            CandidateMoment selectedCandidate,
            MomentStoryStrategy strategy,
            AnimeMomentHookStoryPlan editorialStoryPlan
    ) {
        if (editorialStoryPlan != null) {
            return editorialStoryPlan;
        }

        return animeMomentHookStoryPlanner.plan(
                sourceContent,
                episodeSegments,
                selectedCandidate,
                strategy
        );
    }

    AnimeMomentHookScript resolveScript(
            Long sourceContentId,
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            List<SourceSegment> selectedSegments,
            MomentStoryStrategy strategy,
            AnimeMomentHookStoryPlan storyPlan,
            AnimeMomentHookCandidateDefinition candidateDefinition
    ) {
        if (candidateDefinition != null
                && candidateDefinition.externalEditorial()) {

            AnimeMomentHookEditorialScriptMaterialization materialization =
                    editorialScriptMaterializer.materialize(
                            sourceContentId,
                            candidateDefinition
                    );

            log.info(
                    "[ANIME-MOMENT-HOOK] Using persisted external editorial script. sourceContentId={}, candidateKey={}, model={}",
                    sourceContentId,
                    candidateDefinition.candidateKey(),
                    materialization.model()
            );

            return materialization.script();
        }

        return animeMomentHookScriptWriter.write(
                sourceContent,
                episodeSegments,
                selectedSegments,
                strategy,
                storyPlan
        );
    }

    private AnimeMomentHookPlanResponse buildPlan(
            Long sourceContentId,
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            List<CandidateMoment> responseCandidates,
            CandidateMoment selectedCandidate,
            MomentStoryStrategy strategy,
            AnimeMomentHookStoryPlan editorialStoryPlan,
            AnimeMomentHookCandidateDefinition candidateDefinition
    ) {
        boolean externalEditorial = candidateDefinition != null
                && candidateDefinition.externalEditorial();

        AnimeMomentHookFinalEditorialPlanMaterialization finalEditorial = null;
        AnimeMomentHookFinalEditorialPlanResponse persistedFinalPlan = null;
        AnimeMomentHookStoryPlan storyPlan;
        AnimeMomentHookScript animeScript;
        CreativePlan creativePlan;
        AnimeMomentHookEditorialCreativeTimeline authoritativeTimeline = null;

        if (externalEditorial) {
            /*
             * GPT/ChatGPT now owns the final editorial decision for EXTERNAL mode.
             * A persisted final plan may expand/revise the earlier candidate story
             * range when the Phase 3/4/5A package was not self-contained. There is
             * intentionally no Gemini/AiClient fallback here: missing or stale final
             * editorial input must fail loudly rather than silently render a different
             * creative decision.
             */
            persistedFinalPlan =
                    finalEditorialPlanService.getCurrent(
                            sourceContentId,
                            candidateDefinition.candidateKey()
                    );

            finalEditorial = FINAL_EDITORIAL_PLAN_MATERIALIZER.materialize(
                    persistedFinalPlan,
                    episodeSegments
            );

            storyPlan = finalEditorial.storyPlan();
            animeScript = finalEditorial.script();
            creativePlan = finalEditorial.creativePlan();
            authoritativeTimeline = finalEditorialBoundaryTimeline(
                    candidateDefinition,
                    persistedFinalPlan,
                    creativePlan
            );

            log.info(
                    "[ANIME-MOMENT-HOOK] Using persisted GPT final editorial plan. sourceContentId={}, candidateKey={}, model={}, scenes={}, storyRange={}..{}, plannedDuration={}",
                    sourceContentId,
                    candidateDefinition.candidateKey(),
                    persistedFinalPlan.model(),
                    creativePlan.scenes().size(),
                    persistedFinalPlan.storyStartSeconds(),
                    persistedFinalPlan.storyEndSeconds(),
                    creativePlan.estimatedDurationSeconds()
            );
        } else {
            /*
             * Legacy/Gemini mode is intentionally unchanged. The selected candidate
             * is the nucleus, and the legacy planner/director still owns story and
             * creative selection for non-EXTERNAL providers.
             */
            storyPlan = resolveStoryPlan(
                    sourceContent,
                    episodeSegments,
                    selectedCandidate,
                    strategy,
                    editorialStoryPlan
            );

            List<SourceSegment> legacySelectedSegments =
                    selectStoryRangeSegments(
                            episodeSegments,
                            storyPlan
                    );

            if (legacySelectedSegments.isEmpty()) {
                throw new IllegalStateException(
                        "Anime story-compression plan selected no usable source segments"
                );
            }

            animeScript = resolveScript(
                    sourceContentId,
                    sourceContent,
                    episodeSegments,
                    legacySelectedSegments,
                    strategy,
                    storyPlan,
                    candidateDefinition
            );

            List<AiImageInput> visualContextImages =
                    loadVisualContextImages(
                            sourceContent,
                            legacySelectedSegments
                    );

            creativePlan = animeMomentHookCreativeDirector.direct(
                    sourceContent,
                    legacySelectedSegments,
                    strategy,
                    animeScript,
                    storyPlan,
                    visualContextImages
            );
        }

        List<SourceSegment> selectedSegments =
                selectStoryRangeSegments(
                        episodeSegments,
                        storyPlan
                );

        if (selectedSegments.isEmpty()) {
            throw new IllegalStateException(
                    "Anime final story plan selected no usable source segments"
            );
        }

        boolean externalEditorialPlan = authoritativeTimeline != null;

        CreativeRenderRequest baseRenderRequest = externalEditorialPlan
                ? creativeRenderRequestFactory.createPreservingEditorialBoundaries(
                sourceContent,
                creativePlan
        )
                : creativeRenderRequestFactory.create(
                sourceContent,
                creativePlan
        );

        List<SourceDialogueWord> absoluteDubWords;
        if (externalEditorialPlan) {
            if (persistedFinalPlan == null) {
                throw new IllegalStateException(
                        "External final editorial plan is required for verified source dialogue captions"
                );
            }
            absoluteDubWords = verifiedFinalEditorialDialogueWords(
                    persistedFinalPlan.plan()
            );
        } else {
            List<AnimeDubTranscriptSnapshot> dubTranscriptWindows =
                    animeDubTranscriptCacheService.getOrCreateForScenes(
                            sourceContent,
                            baseRenderRequest.scenes()
                    );

            absoluteDubWords = cleanDialogueWords(
                    mergeTranscriptWords(dubTranscriptWindows),
                    selectedSegments,
                    strategy,
                    animeScript
            );
        }

        List<CreativeScene> boundaryRefinedScenes = externalEditorialPlan
                ? refinePlaySourceBoundariesWithinEditorialTimeline(
                baseRenderRequest.scenes(),
                absoluteDubWords,
                authoritativeTimeline
        )
                : refinePlaySourceBoundaries(
                baseRenderRequest.scenes(),
                absoluteDubWords
        );

        List<CreativeScene> refinedScenes = externalEditorialPlan
                ? animeCreativePlanNormalizer.normalizePreservingEditorialBoundaries(
                boundaryRefinedScenes
        )
                : animeCreativePlanNormalizer.normalize(
                boundaryRefinedScenes
        );

        CreativeRenderRequest refinedRenderRequest =
                withScenes(
                        baseRenderRequest,
                        refinedScenes
                );

        CreativeRenderRequest captionReadyRenderRequest =
                withSourceDialogueWords(
                        refinedRenderRequest,
                        selectSourceDialogueWords(
                                absoluteDubWords,
                                refinedScenes
                        )
                );

        // The external final editorial plan is authoritative: never silently
        // replace approved FIT_BLUR or precise focusX with cached shot analysis.
        // Legacy/nonexternal preparation retains its existing automatic analysis.
        CreativeRenderRequest shotAwareRenderRequest = externalEditorialPlan
                ? withFinalEditorialShotEdits(
                        captionReadyRenderRequest,
                        persistedFinalPlan.plan().scenes()
                )
                : withVideoShotEdits(
                        captionReadyRenderRequest,
                        analyzeVideoShots(sourceContent, refinedScenes)
                );

        CreativeRenderRequest reactionReadyRenderRequest = externalEditorialPlan
                ? withVideoReactionInserts(
                        shotAwareRenderRequest,
                        persistedFinalPlan.plan().scenes()
                )
                : shotAwareRenderRequest;

        CreativeRenderRequest namedRenderRequest =
                withAnimeMomentHookOutputName(
                        sourceContentId,
                        reactionReadyRenderRequest
                );

        CreativeRenderRequest animeRenderRequest =
                withNarrationPlaybackRate(
                        namedRenderRequest,
                        MOMENT_HOOK_NARRATION_PLAYBACK_RATE
                );

        CreativePlan executableCreativePlan =
                buildExecutableCreativePlan(
                        animeRenderRequest
                );

        return new AnimeMomentHookPlanResponse(
                responseCandidates,
                selectedCandidate,
                strategy,
                storyPlan,
                animeScript,
                executableCreativePlan,
                animeRenderRequest
        );
    }


    private AnimeMomentHookEditorialCreativeTimeline finalEditorialBoundaryTimeline(
            AnimeMomentHookCandidateDefinition definition,
            AnimeMomentHookFinalEditorialPlanResponse persisted,
            CreativePlan creativePlan
    ) {
        java.util.Map<Integer, String> storyPurposeByOrder =
                persisted.plan().scenes().stream()
                        .collect(java.util.stream.Collectors.toMap(
                                AnimeMomentHookFinalEditorialPlanSubmission.Scene::order,
                                scene -> scene.storyPurpose() == null
                                        ? ""
                                        : scene.storyPurpose()
                        ));

        List<AnimeMomentHookEditorialCreativeTimeline.Unit> units =
                creativePlan.scenes().stream()
                        .map(scene -> {
                            boolean sourceAudio = "PLAY_SOURCE".equals(scene.type());
                            double start = scene.sourceStartTimeSeconds() == null
                                    ? scene.freezeTimeSeconds()
                                    : scene.sourceStartTimeSeconds();
                            double end = scene.sourceEndTimeSeconds() == null
                                    ? start
                                    : scene.sourceEndTimeSeconds();
                            double available = Math.max(0.0, end - start);

                            return new AnimeMomentHookEditorialCreativeTimeline.Unit(
                                    scene.order(),
                                    sourceAudio ? "SOURCE_AUDIO_REGION" : "NARRATION_REGION",
                                    scene.type(),
                                    null,
                                    sourceAudio ? "final-scene-" + scene.order() : null,
                                    null,
                                    null,
                                    start,
                                    end,
                                    available,
                                    available > 0.0,
                                    sourceAudio ? null : scene.durationSeconds(),
                                    "NARRATION_OVER_SOURCE".equals(scene.type()),
                                    scene.segmentIds() == null ? List.of() : scene.segmentIds(),
                                    "EXACT_PERSISTED_FINAL_EDITORIAL_RANGE",
                                    "PERSISTED_EXTERNAL_FINAL_EDITORIAL",
                                    scene.voiceoverText(),
                                    storyPurposeByOrder.getOrDefault(scene.order(), ""),
                                    sourceAudio ? "FINAL_SOURCE_AUDIO" : null,
                                    sourceAudio ? "REQUIRED" : null,
                                    sourceAudio,
                                    sourceAudio
                            );
                        })
                        .toList();

        return new AnimeMomentHookEditorialCreativeTimeline(
                definition.sourceOrder(),
                definition.candidateKey(),
                persisted.sourceFingerprint(),
                persisted.contextFingerprint(),
                persisted.editorialPackageVersion(),
                persisted.scriptVersion(),
                persisted.model(),
                persisted.targetShortSeconds(),
                persisted.storyStartSeconds(),
                persisted.storyEndSeconds(),
                units
        );
    }



    CreativePlan buildExecutableCreativePlan(
            CreativeRenderRequest request
    ) {

        if (request == null
                || request.scenes() == null
                || request.scenes().isEmpty()) {

            throw new IllegalStateException(
                    "Anime render request must contain executable scenes"
            );
        }

        double exactDurationSeconds = 0.0;

        for (CreativeScene scene : request.scenes()) {
            exactDurationSeconds +=
                    executableSceneDurationSeconds(scene);
        }

        int executableDurationSeconds =
                (int) Math.ceil(exactDurationSeconds);

        if (executableDurationSeconds <= 0) {
            throw new IllegalStateException(
                    "Anime executable duration must be positive"
            );
        }

        if (executableDurationSeconds
                > AnimeShortMode.MOMENT_HOOK.maximumDurationSeconds()) {

            throw new IllegalStateException(
                    "Anime executable plan exceeds "
                            + AnimeShortMode.MOMENT_HOOK.maximumDurationSeconds()
                            + " seconds after normalization: "
                            + executableDurationSeconds
            );
        }

        return new CreativePlan(
                executableDurationSeconds,
                List.copyOf(request.scenes())
        );
    }

    double executableSceneDurationSeconds(
            CreativeScene scene
    ) {

        if (scene == null) {
            throw new IllegalStateException(
                    "Anime executable plan contains a null scene"
            );
        }

        /*
         * PLAY_SOURCE duration is determined by the actual normalized source
         * range. This is the exact bug that previously allowed an AI scene to
         * claim 20 seconds while selecting 40 seconds of anime footage.
         *
         * NARRATION_OVER_SOURCE is different: the moving source is only the
         * visual bed and the scene ends with generated narration, so its
         * planned final duration remains scene.durationSeconds(). The media
         * worker separately rejects voiceover that outlives the source range.
         */
        if ("PLAY_SOURCE".equals(scene.type())
                && scene.sourceStartTimeSeconds() != null
                && scene.sourceEndTimeSeconds() != null) {

            double duration =
                    scene.sourceEndTimeSeconds()
                            - scene.sourceStartTimeSeconds();

            if (duration <= 0) {
                throw new IllegalStateException(
                        "PLAY_SOURCE contains an invalid executable source range"
                );
            }

            return duration;
        }

        if (scene.durationSeconds() == null
                || scene.durationSeconds() <= 0) {

            throw new IllegalStateException(
                    "Anime executable scene duration must be positive"
            );
        }

        return scene.durationSeconds();
    }

    private SourceContent getSourceContent(
            Long sourceContentId
    ) {

        return sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(
                        () ->
                                new ResourceNotFoundException(
                                        "Source content not found with id: "
                                                + sourceContentId
                                )
                );
    }

    private void validateAnimeSource(
            SourceContent sourceContent
    ) {

        if (sourceContent.getUrl() == null
                || !sourceContent.getUrl()
                .trim()
                .toLowerCase()
                .startsWith("local-media:")) {

            throw new IllegalArgumentException(
                    "Anime Moment Hook currently requires a local-media anime source"
            );
        }
    }

    private void validateStrategy(
            MomentStoryStrategy strategy
    ) {

        if (strategy == null) {
            throw new IllegalStateException(
                    "Anime strategist returned no strategy"
            );
        }

        if (strategy.selectedSegmentIds() == null
                || strategy.selectedSegmentIds().isEmpty()) {

            throw new IllegalStateException(
                    "Anime strategist selected no source segments"
            );
        }

        if (isBlank(strategy.hook())) {
            throw new IllegalStateException(
                    "Anime strategy hook is required"
            );
        }

        if (isBlank(strategy.retentionStyle())) {
            throw new IllegalStateException(
                    "Anime strategy retentionStyle is required"
            );
        }

        if (isBlank(strategy.endingStyle())) {
            throw new IllegalStateException(
                    "Anime strategy endingStyle is required"
            );
        }

        if (isBlank(strategy.engagementClose())) {
            throw new IllegalStateException(
                    "Anime strategy engagementClose is required"
            );
        }
    }

    List<SourceSegment> selectCandidateSegments(
            List<SourceSegment> episodeSegments,
            CandidateMoment selectedCandidate
    ) {

        Set<Long> selectedIds =
                Set.copyOf(
                        selectedCandidate.segmentIds()
                );

        return episodeSegments.stream()
                .filter(
                        segment ->
                                selectedIds.contains(
                                        segment.getId()
                                )
                )
                .sorted(
                        Comparator.comparing(
                                SourceSegment::getSegmentIndex
                        )
                )
                .toList();
    }

    List<SourceSegment> selectStoryRangeSegments(
            List<SourceSegment> episodeSegments,
            AnimeMomentHookStoryPlan storyPlan
    ) {
        if (episodeSegments == null
                || episodeSegments.isEmpty()) {
            return List.of();
        }

        if (storyPlan == null
                || storyPlan.narrativeStartSegmentId() == null
                || storyPlan.narrativeEndSegmentId() == null) {
            throw new IllegalArgumentException(
                    "Anime story-compression range is required"
            );
        }

        SourceSegment start = episodeSegments.stream()
                .filter(segment ->
                        storyPlan.narrativeStartSegmentId()
                                .equals(segment.getId()))
                .findFirst()
                .orElseThrow(() ->
                        new IllegalStateException(
                                "Anime story start segment was not found"
                        ));

        SourceSegment end = episodeSegments.stream()
                .filter(segment ->
                        storyPlan.narrativeEndSegmentId()
                                .equals(segment.getId()))
                .findFirst()
                .orElseThrow(() ->
                        new IllegalStateException(
                                "Anime story end segment was not found"
                        ));

        int startIndex = start.getSegmentIndex();
        int endIndex = end.getSegmentIndex();

        if (startIndex > endIndex) {
            throw new IllegalStateException(
                    "Anime story-compression range is not chronological"
            );
        }

        return episodeSegments.stream()
                .filter(segment ->
                        segment.getSegmentIndex() >= startIndex
                                && segment.getSegmentIndex() <= endIndex)
                .sorted(Comparator.comparing(SourceSegment::getSegmentIndex))
                .toList();
    }

    private CandidateMoment resolveSelectedCandidate(
            List<CandidateMoment> candidates,
            MomentStoryStrategy strategy
    ) {

        Set<Long> strategyIds =
                Set.copyOf(
                        strategy.selectedSegmentIds()
                );

        return candidates.stream()
                .max(
                        Comparator.comparingInt(
                                candidate ->
                                        overlapCount(
                                                candidate,
                                                strategyIds
                                        )
                        )
                )
                .orElseThrow(
                        () ->
                                new IllegalStateException(
                                        "Unable to resolve selected anime candidate"
                                )
                );
    }

    private int overlapCount(
            CandidateMoment candidate,
            Set<Long> strategyIds
    ) {

        if (candidate == null
                || candidate.segmentIds() == null) {
            return 0;
        }

        return (int) candidate.segmentIds()
                .stream()
                .filter(strategyIds::contains)
                .count();
    }

    private CreativeRenderRequest withAnimeMomentHookOutputName(
            Long sourceContentId,
            CreativeRenderRequest request
    ) {

        return new CreativeRenderRequest(
                request.sourceUrl(),
                request.scenes(),
                "content-"
                        + sourceContentId
                        + "-moment-hook-v4-1-story-compression.mp4",
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                request.narrationPlaybackRate(),
                request.sourceDialogueWords(),
                request.videoShotEdits(),
                request.videoReactionInserts(),
                request.pictureGrade(),
                request.renderProfile()
        );
    }

    private CreativeRenderRequest withNarrationPlaybackRate(
            CreativeRenderRequest request,
            double narrationPlaybackRate
    ) {
        return new CreativeRenderRequest(
                request.sourceUrl(),
                request.scenes(),
                request.outputName(),
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                narrationPlaybackRate,
                request.sourceDialogueWords(),
                request.videoShotEdits(),
                request.videoReactionInserts(),
                request.pictureGrade(),
                request.renderProfile()
        );
    }

    private CreativeRenderRequest withScenes(
            CreativeRenderRequest request,
            List<CreativeScene> scenes
    ) {
        return new CreativeRenderRequest(
                request.sourceUrl(),
                scenes,
                request.outputName(),
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                request.narrationPlaybackRate(),
                request.sourceDialogueWords(),
                request.videoShotEdits(),
                request.videoReactionInserts(),
                request.pictureGrade(),
                request.renderProfile()
        );
    }

    private CreativeRenderRequest withSourceDialogueWords(
            CreativeRenderRequest request,
            List<SourceDialogueWord> words
    ) {
        return new CreativeRenderRequest(
                request.sourceUrl(),
                request.scenes(),
                request.outputName(),
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                request.narrationPlaybackRate(),
                words,
                request.videoShotEdits(),
                request.videoReactionInserts(),
                request.pictureGrade(),
                request.renderProfile()
        );
    }

    private CreativeRenderRequest withVideoShotEdits(
            CreativeRenderRequest request,
            List<VideoShotEdit> edits
    ) {
        return new CreativeRenderRequest(
                request.sourceUrl(),
                request.scenes(),
                request.outputName(),
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                request.narrationPlaybackRate(),
                request.sourceDialogueWords(),
                edits,
                request.videoReactionInserts(),
                request.pictureGrade(),
                request.renderProfile()
        );
    }

    static CreativeRenderRequest withFinalEditorialShotEdits(
            CreativeRenderRequest request,
            List<AnimeMomentHookFinalEditorialPlanSubmission.Scene> planned
    ) {
        List<VideoShotEdit> approved = new ArrayList<>();
        for (var planScene : planned) {
            var edits = planScene.videoShotEdits();
            if (edits == null || edits.isEmpty()) {
                // Without manually approved edits the per-scene framing wins.
                // Source shot detectors must not overwrite deliberate wide-safe intent.
                continue;
            }
            CreativeScene actual = request.scenes().stream()
                    .filter(item -> java.util.Objects.equals(item.order(), planScene.order()))
                    .findFirst()
                    .orElseThrow(() -> new IllegalStateException(
                            "Approved shot edit scene disappeared during materialization"));
            if (!"PLAY_SOURCE".equals(actual.type())
                    && !"NARRATION_OVER_SOURCE".equals(actual.type())) {
                throw new IllegalStateException(
                        "Approved moving source shot edit no longer has moving source");
            }
            if (actual.sourceStartTimeSeconds() == null
                    || actual.sourceEndTimeSeconds() == null) {
                throw new IllegalStateException(
                        "Approved source edits require materialized source timestamps");
            }
            double clock = actual.sourceStartTimeSeconds();
            for (var edit : edits) {
                if (edit == null || edit.startTimeSeconds() == null
                        || edit.endTimeSeconds() == null
                        || Math.abs(edit.startTimeSeconds() - clock) > 0.001
                        || edit.endTimeSeconds() <= clock + 0.02
                        || edit.endTimeSeconds() > actual.sourceEndTimeSeconds() + 0.001) {
                    throw new IllegalStateException(
                            "Approved source shot edits no longer partition the materialized scene");
                }
                approved.add(new VideoShotEdit(
                        planScene.order(), edit.startTimeSeconds(), edit.endTimeSeconds(),
                        edit.framing(), "STATIC", null, edit.focusX(), null));
                clock = edit.endTimeSeconds();
            }
            if (Math.abs(clock - actual.sourceEndTimeSeconds()) > 0.001) {
                throw new IllegalStateException(
                        "Approved shot edits must cover the entire materialized source scene");
            }
        }
        return new CreativeRenderRequest(
                request.sourceUrl(), request.scenes(), request.outputName(),
                request.imageFramingPolicy(), request.videoFramingPolicy(),
                request.outputFrameRate(), request.narrationPlaybackRate(),
                request.sourceDialogueWords(),
                approved.isEmpty() ? null : List.copyOf(approved),
                request.videoReactionInserts(),
                request.pictureGrade(), request.renderProfile());
    }

    static CreativeRenderRequest withVideoReactionInserts(
            CreativeRenderRequest request,
            List<AnimeMomentHookFinalEditorialPlanSubmission.Scene> planned
    ) {
        List<SourceVideoReactionInsert> inserts = new ArrayList<>();
        for (AnimeMomentHookFinalEditorialPlanSubmission.Scene scene : planned) {
            var edit = scene.videoReactionInsert();
            if (edit == null) {
                continue;
            }
            CreativeScene materialized = request.scenes().stream()
                    .filter(item -> java.util.Objects.equals(item.order(), scene.order()))
                    .findFirst()
                    .orElseThrow(() -> new IllegalStateException(
                            "Final reaction source scene is missing after materialization"));
            if (!"SOURCE_AUDIO".equalsIgnoreCase(scene.type())
                    || !"PLAY_SOURCE".equals(materialized.type())
                    || materialized.sourceStartTimeSeconds() == null
                    || materialized.sourceEndTimeSeconds() == null
                    || edit.destinationStartTimeSeconds() < materialized.sourceStartTimeSeconds()
                    || edit.destinationEndTimeSeconds() > materialized.sourceEndTimeSeconds() + 1e-6) {
                throw new IllegalStateException(
                        "Final reaction insert violates materialized original-audio bounds");
            }
            inserts.add(new SourceVideoReactionInsert(
                    scene.order(), edit.destinationStartTimeSeconds(),
                    edit.destinationEndTimeSeconds(),
                    edit.visualSourceStartTimeSeconds(), edit.framing()));
        }
        if (inserts.size() > 1) {
            throw new IllegalStateException("Only one source reaction insert per Short is supported");
        }
        return new CreativeRenderRequest(
                request.sourceUrl(), request.scenes(), request.outputName(),
                request.imageFramingPolicy(), request.videoFramingPolicy(),
                request.outputFrameRate(), request.narrationPlaybackRate(),
                request.sourceDialogueWords(), request.videoShotEdits(),
                inserts.isEmpty() ? null : List.copyOf(inserts),
                request.pictureGrade(), request.renderProfile());
    }

    private List<AiImageInput> loadVisualContextImages(
            SourceContent sourceContent,
            List<SourceSegment> selectedSegments
    ) {
        if (sourceContent == null
                || selectedSegments == null
                || selectedSegments.isEmpty()) {
            return List.of();
        }

        double startTimeSeconds =
                selectedSegments.stream()
                        .filter(segment -> segment != null
                                && segment.getStartTimeSeconds() != null)
                        .mapToDouble(SourceSegment::getStartTimeSeconds)
                        .min()
                        .orElse(Double.NaN);

        double endTimeSeconds =
                selectedSegments.stream()
                        .filter(segment -> segment != null
                                && segment.getEndTimeSeconds() != null)
                        .mapToDouble(SourceSegment::getEndTimeSeconds)
                        .max()
                        .orElse(Double.NaN);

        if (!Double.isFinite(startTimeSeconds)
                || !Double.isFinite(endTimeSeconds)
                || endTimeSeconds <= startTimeSeconds) {
            return List.of();
        }

        try {
            LocalAnimeMediaClient.VisualContext visualContext =
                    localAnimeMediaClient.visualContext(
                            localMediaRelativePath(sourceContent.getUrl()),
                            startTimeSeconds,
                            endTimeSeconds,
                            visualContextSampleCount(
                                    startTimeSeconds,
                                    endTimeSeconds
                            )
                    );

            if (visualContext == null
                    || visualContext.samples() == null
                    || visualContext.samples().isEmpty()) {
                return List.of();
            }

            List<AiImageInput> images =
                    visualContext.samples().stream()
                            .filter(sample -> sample != null
                                    && sample.base64Data() != null
                                    && !sample.base64Data().isBlank())
                            .map(sample -> new AiImageInput(
                                    "ANIME FRAME sample="
                                            + String.format(
                                            Locale.ROOT,
                                            "%.3fs",
                                            sample.sampleTimeSeconds()
                                    )
                                            + " | source shot="
                                            + String.format(
                                            Locale.ROOT,
                                            "%.3f-%.3fs",
                                            sample.shotStartTimeSeconds(),
                                            sample.shotEndTimeSeconds()
                                    ),
                                    sample.mimeType() == null
                                            || sample.mimeType().isBlank()
                                            ? "image/jpeg"
                                            : sample.mimeType(),
                                    sample.base64Data()
                            ))
                            .toList();

            log.info(
                    "[ANIME-VISUAL-CONTEXT] Loaded {} representative frames for candidate range {}..{}",
                    images.size(),
                    startTimeSeconds,
                    endTimeSeconds
            );

            return images;

        } catch (RuntimeException exception) {
            /*
             * Visual context improves creative selection but is not required
             * for a renderable plan. Fall back to transcript/timestamp planning
             * rather than failing the whole Moment Hook pipeline.
             */
            log.warn(
                    "[ANIME-VISUAL-CONTEXT] Visual sampling unavailable; continuing with transcript-only creative planning",
                    exception
            );
            return List.of();
        }
    }

    private List<VideoShotEdit> analyzeVideoShots(
            SourceContent sourceContent,
            List<CreativeScene> scenes
    ) {
        if (sourceContent == null || scenes == null || scenes.isEmpty()) {
            return List.of();
        }

        try {
            if (animeEpisodeVideoAnalysisService != null) {
                List<VideoShotEdit> cached =
                        animeEpisodeVideoAnalysisService.findEditsForScenes(
                                sourceContent,
                                scenes
                        );

                if (!cached.isEmpty()) {
                    log.info(
                            "[ANIME-SHOT] Reusing {} cached episode-level shot edits. sourceContentId={}",
                            cached.size(),
                            sourceContent.getId()
                    );
                    return cached;
                }
            }
        } catch (RuntimeException exception) {
            log.warn(
                    "[ANIME-SHOT] Cached episode analysis unavailable; falling back to candidate-range analysis",
                    exception
            );
        }

        String relativePath = localMediaRelativePath(sourceContent.getUrl());
        List<LocalAnimeMediaClient.ShotAnalysisSceneRequest> requests = scenes.stream()
                .filter(scene -> scene != null
                        && ("PLAY_SOURCE".equals(scene.type())
                        || "NARRATION_OVER_SOURCE".equals(scene.type())))
                .filter(scene -> scene.sourceStartTimeSeconds() != null
                        && scene.sourceEndTimeSeconds() != null
                        && scene.sourceEndTimeSeconds() - scene.sourceStartTimeSeconds() >= 2.0)
                .map(scene -> new LocalAnimeMediaClient.ShotAnalysisSceneRequest(
                        scene.order(),
                        scene.sourceStartTimeSeconds(),
                        scene.sourceEndTimeSeconds()
                ))
                .toList();
        if (requests.isEmpty()) {
            return List.of();
        }
        try {
            LocalAnimeMediaClient.ShotAnalysis analysis =
                    localAnimeMediaClient.shotAnalysis(relativePath, requests);
            if (analysis == null || analysis.edits() == null) {
                return List.of();
            }
            return analysis.edits().stream()
                    .map(edit -> new VideoShotEdit(
                            edit.sceneOrder(), edit.startTimeSeconds(), edit.endTimeSeconds(),
                            edit.framing(), edit.motion(), edit.faceCount(), edit.focusX(), edit.confidence()
                    ))
                    .toList();
        } catch (RuntimeException exception) {
            log.warn("[ANIME-SHOT] Visual analysis unavailable; retaining PORTRAIT_CENTER fallback", exception);
            return List.of();
        }
    }

    private int visualContextSampleCount(
            double startTimeSeconds,
            double endTimeSeconds
    ) {
        double durationSeconds = Math.max(
                0.0,
                endTimeSeconds - startTimeSeconds
        );

        int durationAwareSamples =
                (int) Math.ceil(durationSeconds / 12.0);

        // The media-worker visual-context endpoint accepts at most 18 samples.
        // Keep the application contract within that renderer capability instead
        // of letting long candidates fail with HTTP 422.
        return Math.max(
                6,
                Math.min(18, durationAwareSamples)
        );
    }

    private String localMediaRelativePath(String sourceUrl) {
        if (sourceUrl == null || !sourceUrl.toLowerCase(Locale.ROOT).startsWith("local-media:///")) {
            throw new IllegalStateException("Anime shot analysis requires local-media:/// source URL");
        }
        return java.net.URLDecoder.decode(
                sourceUrl.substring("local-media:///".length()),
                java.nio.charset.StandardCharsets.UTF_8
        );
    }

    List<SourceDialogueWord> verifiedFinalEditorialDialogueWords(
            AnimeMomentHookFinalEditorialPlanSubmission plan
    ) {
        if (plan == null || plan.scenes() == null || plan.scenes().isEmpty()) {
            return List.of();
        }

        // P03 immutable WhisperX indices are not a running caption ordinal.
        // Preserve them unmodified, or carry explicit supplemental provenance.
        // This extraction consumes ONLY a final plan that has already passed
        // the fail-closed episode/source word and timing validation service.
        java.util.Map<String, AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord> unique =
                new java.util.LinkedHashMap<>();

        plan.scenes().stream()
                .filter(java.util.Objects::nonNull)
                .filter(scene -> scene.type() != null
                        && "SOURCE_AUDIO".equalsIgnoreCase(scene.type().trim()))
                .filter(scene -> scene.sourceDialogueWords() != null)
                .flatMap(scene -> scene.sourceDialogueWords().stream())
                .filter(java.util.Objects::nonNull)
                .filter(word -> !Boolean.FALSE.equals(word.display()))
                .sorted(java.util.Comparator
                        .<AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord>comparingDouble(
                                word -> word.startTimeSeconds() == null
                                        ? Double.POSITIVE_INFINITY
                                        : word.startTimeSeconds())
                        .thenComparingInt(word -> word.wordIndex() == null
                                ? Integer.MAX_VALUE : word.wordIndex())
                        .thenComparing(word -> word.supplementaryTokenId() == null
                                ? "" : word.supplementaryTokenId()))
                .forEach(word -> {
                    if ((word.wordIndex() == null)
                            == (word.supplementaryTokenId() == null)) {
                        throw new IllegalArgumentException(
                                "Verified original actor word needs exactly one provenance identity"
                        );
                    }
                    String key = word.wordIndex() != null
                            ? "indexed:" + word.wordIndex()
                            : "supplemental:" + word.supplementaryTokenId();
                    var existing = unique.putIfAbsent(key, word);
                    if (existing != null && (!java.util.Objects.equals(
                            existing.verifiedText(), word.verifiedText())
                            || !java.util.Objects.equals(
                            existing.startTimeSeconds(), word.startTimeSeconds())
                            || !java.util.Objects.equals(
                            existing.endTimeSeconds(), word.endTimeSeconds()))) {
                        throw new IllegalArgumentException(
                                "Conflicting source actor word provenance: " + key
                        );
                    }
                });

        List<SourceDialogueWord> verified = new ArrayList<>(unique.size());
        for (AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord word
                : unique.values()) {
            if (word.wordIndex() != null) {
                verified.add(new SourceDialogueWord(
                        word.wordIndex(), word.verifiedText(),
                        word.startTimeSeconds(), word.endTimeSeconds(),
                        word.confidence(), true
                ));
            } else {
                verified.add(SourceDialogueWord.supplementary(
                        word.supplementaryTokenId(), word.verifiedText(),
                        word.startTimeSeconds(), word.endTimeSeconds(),
                        word.confidence()
                ));
            }
        }
        return List.copyOf(verified);
    }

    List<SourceDialogueWord> cleanDialogueWords(
            List<SourceDialogueWord> words,
            List<SourceSegment> selectedSegments,
            MomentStoryStrategy strategy,
            AnimeMomentHookScript script
    ) {
        if (words == null || words.isEmpty()) {
            return List.of();
        }
        Set<String> canonical = new java.util.LinkedHashSet<>();
        java.util.Map<String, String> canonicalByLower = new java.util.LinkedHashMap<>();
        java.util.function.Consumer<String> collect = text -> {
            if (text == null) return;
            java.util.regex.Matcher matcher = java.util.regex.Pattern
                    .compile("\\b[\\p{L}][\\p{L}'’-]{3,}\\b")
                    .matcher(text);
            while (matcher.find()) {
                String token = matcher.group();
                if (Character.isUpperCase(token.codePointAt(0))) {
                    canonical.add(token);
                    canonicalByLower.putIfAbsent(token.toLowerCase(Locale.ROOT), token);
                }
            }
        };
        if (selectedSegments != null) selectedSegments.forEach(segment -> collect.accept(segment.getText()));
        if (strategy != null) {
            collect.accept(strategy.coreFact()); collect.accept(strategy.hook()); collect.accept(strategy.creativeAngle());
            if (strategy.storyBeats() != null) strategy.storyBeats().forEach(collect);
        }
        if (script != null) {
            collect.accept(script.title()); collect.accept(script.hook()); collect.accept(script.engagementClose());
            if (script.narrationBlocks() != null) script.narrationBlocks().forEach(collect);
        }
        List<SourceDialogueWord> cleaned = new ArrayList<>(words.size());
        for (SourceDialogueWord word : words) {
            String raw = word.text();
            String core = normalizeDialogueToken(raw);
            String replacement = canonicalByLower.get(core);
            if (replacement == null && !core.isBlank()) {
                replacement = closestCanonicalToken(core, canonical);
            }
            String text = replacement == null ? raw : replaceDialogueCore(raw, replacement);
            cleaned.add(new SourceDialogueWord(
                    cleaned.size(), text, word.startTimeSeconds(), word.endTimeSeconds(), word.confidence()
            ));
        }
        return List.copyOf(cleaned);
    }

    private String closestCanonicalToken(String token, Set<String> canonical) {
        String best = null;
        double bestScore = 0.0;
        for (String candidate : canonical) {
            String normalized = candidate.toLowerCase(Locale.ROOT);
            if (normalized.equals(token)) return candidate;
            int distance = levenshtein(token, normalized);
            double score = 1.0 - (double) distance / Math.max(token.length(), normalized.length());
            boolean prefixMatch = token.length() >= 4
                    && (normalized.startsWith(token) || token.startsWith(normalized));
            if ((score >= 0.72 || prefixMatch) && score > bestScore) {
                bestScore = score;
                best = candidate;
            }
        }
        return best;
    }

    private int levenshtein(String left, String right) {
        int[] previous = new int[right.length() + 1];
        for (int j = 0; j <= right.length(); j++) previous[j] = j;
        for (int i = 1; i <= left.length(); i++) {
            int[] current = new int[right.length() + 1];
            current[0] = i;
            for (int j = 1; j <= right.length(); j++) {
                int cost = left.charAt(i - 1) == right.charAt(j - 1) ? 0 : 1;
                current[j] = Math.min(Math.min(current[j - 1] + 1, previous[j] + 1), previous[j - 1] + cost);
            }
            previous = current;
        }
        return previous[right.length()];
    }

    private String replaceDialogueCore(String raw, String replacement) {
        if (raw == null || raw.isBlank()) return raw;
        int start = 0;
        while (start < raw.length() && !Character.isLetterOrDigit(raw.charAt(start))) start++;
        int end = raw.length();
        while (end > start && !Character.isLetterOrDigit(raw.charAt(end - 1))) end--;
        return raw.substring(0, start) + replacement + raw.substring(end);
    }

    List<SourceDialogueWord> mergeTranscriptWords(
            List<AnimeDubTranscriptSnapshot> snapshots
    ) {
        if (snapshots == null || snapshots.isEmpty()) {
            return List.of();
        }

        List<SourceDialogueWord> sorted = snapshots.stream()
                .filter(snapshot -> snapshot != null && snapshot.words() != null)
                .flatMap(snapshot -> snapshot.words().stream())
                .filter(word -> word != null)
                .filter(word -> word.text() != null && !word.text().isBlank())
                .filter(this::hasUsableDialogueConfidence)
                .sorted(Comparator
                        .comparingDouble(SourceDialogueWord::startTimeSeconds)
                        .thenComparingDouble(SourceDialogueWord::endTimeSeconds)
                        .thenComparing(SourceDialogueWord::text))
                .toList();

        List<SourceDialogueWord> merged = new ArrayList<>();

        for (SourceDialogueWord candidate : sorted) {
            int duplicateIndex = findFuzzyTranscriptDuplicate(
                    merged,
                    candidate
            );

            if (duplicateIndex >= 0) {
                SourceDialogueWord existing =
                        merged.get(duplicateIndex);

                if (dialogueConfidence(candidate)
                        > dialogueConfidence(existing)) {
                    merged.set(
                            duplicateIndex,
                            candidate
                    );
                }

                continue;
            }

            merged.add(candidate);
        }

        merged.sort(Comparator
                .comparingDouble(SourceDialogueWord::startTimeSeconds)
                .thenComparingDouble(SourceDialogueWord::endTimeSeconds)
                .thenComparing(SourceDialogueWord::text));

        List<SourceDialogueWord> reindexed =
                new ArrayList<>(merged.size());

        for (int index = 0; index < merged.size(); index++) {
            SourceDialogueWord word = merged.get(index);

            reindexed.add(new SourceDialogueWord(
                    index,
                    word.text(),
                    word.startTimeSeconds(),
                    word.endTimeSeconds(),
                    word.confidence(),
                    word.verified()
            ));
        }

        return List.copyOf(reindexed);
    }

    private boolean hasUsableDialogueConfidence(
            SourceDialogueWord word
    ) {
        return word.confidence() == null
                || word.confidence() >= MIN_SOURCE_DIALOGUE_CONFIDENCE;
    }

    private int findFuzzyTranscriptDuplicate(
            List<SourceDialogueWord> merged,
            SourceDialogueWord candidate
    ) {
        String candidateText =
                normalizeDialogueToken(candidate.text());

        for (int index = merged.size() - 1; index >= 0; index--) {
            SourceDialogueWord existing = merged.get(index);

            if (candidate.startTimeSeconds()
                    - existing.endTimeSeconds()
                    > TRANSCRIPT_DUPLICATE_SCAN_BACK_SECONDS) {
                break;
            }

            if (!normalizeDialogueToken(existing.text())
                    .equals(candidateText)) {
                continue;
            }

            double overlapSeconds = Math.min(
                    existing.endTimeSeconds(),
                    candidate.endTimeSeconds()
            ) - Math.max(
                    existing.startTimeSeconds(),
                    candidate.startTimeSeconds()
            );

            double shorterDuration = Math.min(
                    existing.endTimeSeconds()
                            - existing.startTimeSeconds(),
                    candidate.endTimeSeconds()
                            - candidate.startTimeSeconds()
            );

            boolean substantiallyOverlapping =
                    shorterDuration > 0.0
                            && overlapSeconds
                            >= shorterDuration * 0.50;

            boolean nearlySameTiming =
                    Math.abs(
                            existing.startTimeSeconds()
                                    - candidate.startTimeSeconds()
                    ) <= TRANSCRIPT_DUPLICATE_START_TOLERANCE_SECONDS
                            && Math.abs(
                            existing.endTimeSeconds()
                                    - candidate.endTimeSeconds()
                    ) <= TRANSCRIPT_DUPLICATE_END_TOLERANCE_SECONDS;

            if (substantiallyOverlapping || nearlySameTiming) {
                return index;
            }
        }

        return -1;
    }

    private String normalizeDialogueToken(String text) {
        return text == null
                ? ""
                : text.trim()
                .toLowerCase(Locale.ROOT)
                .replace("’", "'")
                .replaceAll(
                        "^[^\\p{L}\\p{N}']+|[^\\p{L}\\p{N}']+$",
                        ""
                );
    }

    private double dialogueConfidence(
            SourceDialogueWord word
    ) {
        return word.confidence() == null
                ? -1.0
                : word.confidence();
    }


    List<CreativeScene> refinePlaySourceBoundariesWithinEditorialTimeline(
            List<CreativeScene> scenes,
            List<SourceDialogueWord> absoluteWords,
            AnimeMomentHookEditorialCreativeTimeline timeline
    ) {
        List<CreativeScene> refined = refinePlaySourceBoundaries(
                scenes,
                absoluteWords
        );

        if (timeline == null
                || timeline.units() == null
                || timeline.units().isEmpty()) {
            return refined;
        }

        java.util.Map<Integer, AnimeMomentHookEditorialCreativeTimeline.Unit> unitsByOrder =
                timeline.units().stream()
                        .collect(java.util.stream.Collectors.toMap(
                                AnimeMomentHookEditorialCreativeTimeline.Unit::order,
                                unit -> unit
                        ));

        List<CreativeScene> clamped = new ArrayList<>(refined.size());

        for (CreativeScene scene : refined) {
            if (scene == null
                    || !"PLAY_SOURCE".equals(scene.type())
                    || scene.sourceStartTimeSeconds() == null
                    || scene.sourceEndTimeSeconds() == null) {
                clamped.add(scene);
                continue;
            }

            AnimeMomentHookEditorialCreativeTimeline.Unit unit =
                    unitsByOrder.get(scene.order());

            if (unit == null
                    || !"SOURCE_AUDIO_REGION".equals(unit.type())) {
                throw new IllegalStateException(
                        "PLAY_SOURCE scene no longer maps to authoritative SOURCE_AUDIO_REGION. order="
                                + scene.order()
                );
            }

            double start = Math.max(
                    scene.sourceStartTimeSeconds(),
                    unit.sourceStartTimeSeconds()
            );
            double end = Math.min(
                    scene.sourceEndTimeSeconds(),
                    unit.sourceEndTimeSeconds()
            );

            if (end <= start) {
                throw new IllegalStateException(
                        "Refined PLAY_SOURCE range became invalid inside authoritative region. order="
                                + scene.order()
                );
            }

            clamped.add(
                    scene.withResolvedSourceTiming(
                            roundMillis(start),
                            roundMillis(end),
                            scene.freezeTimeSeconds()
                    )
            );
        }

        return List.copyOf(clamped);
    }

    List<CreativeScene> refinePlaySourceBoundaries(
            List<CreativeScene> scenes,
            List<SourceDialogueWord> absoluteWords
    ) {
        if (scenes == null || scenes.isEmpty()
                || absoluteWords == null || absoluteWords.isEmpty()) {
            return scenes == null ? List.of() : List.copyOf(scenes);
        }

        List<SourceDialogueWord> sortedWords = absoluteWords.stream()
                .sorted(Comparator
                        .comparingDouble(SourceDialogueWord::startTimeSeconds)
                        .thenComparingDouble(SourceDialogueWord::endTimeSeconds))
                .toList();

        List<CreativeScene> refined = new ArrayList<>(scenes.size());
        for (CreativeScene scene : scenes) {
            refined.add(refinePlaySourceBoundary(scene, sortedWords));
        }
        return List.copyOf(refined);
    }

    private CreativeScene refinePlaySourceBoundary(
            CreativeScene scene,
            List<SourceDialogueWord> sortedWords
    ) {
        if (scene == null
                || !"PLAY_SOURCE".equals(scene.type())
                || scene.sourceStartTimeSeconds() == null
                || scene.sourceEndTimeSeconds() == null
                || scene.sourceEndTimeSeconds() <= scene.sourceStartTimeSeconds()) {
            return scene;
        }

        final double maxBoundaryExtensionSeconds = 6.0;
        final double maxConnectedWordGapSeconds = 1.0;
        double originalStart = scene.sourceStartTimeSeconds();
        double originalEnd = scene.sourceEndTimeSeconds();

        int firstOverlap = -1;
        int lastOverlap = -1;
        for (int index = 0; index < sortedWords.size(); index++) {
            SourceDialogueWord word = sortedWords.get(index);
            if (word.endTimeSeconds() > originalStart
                    && word.startTimeSeconds() < originalEnd) {
                if (firstOverlap < 0) {
                    firstOverlap = index;
                }
                lastOverlap = index;
            }
        }

        if (firstOverlap < 0) {
            return scene;
        }

        double refinedStart = Math.min(
                originalStart,
                Math.max(
                        originalStart - maxBoundaryExtensionSeconds,
                        sortedWords.get(firstOverlap).startTimeSeconds()
                )
        );
        double refinedEnd = Math.max(
                originalEnd,
                Math.min(
                        originalEnd + maxBoundaryExtensionSeconds,
                        sortedWords.get(lastOverlap).endTimeSeconds()
                )
        );

        int cursor = firstOverlap - 1;
        int nextIndex = firstOverlap;
        while (cursor >= 0) {
            SourceDialogueWord previous = sortedWords.get(cursor);
            SourceDialogueWord next = sortedWords.get(nextIndex);
            double gap = Math.max(0.0, next.startTimeSeconds() - previous.endTimeSeconds());
            if (gap > maxConnectedWordGapSeconds
                    || previous.endTimeSeconds() < originalStart - maxBoundaryExtensionSeconds) {
                break;
            }
            refinedStart = Math.min(
                    refinedStart,
                    Math.max(
                            originalStart - maxBoundaryExtensionSeconds,
                            previous.startTimeSeconds()
                    )
            );
            nextIndex = cursor;
            cursor--;
        }

        cursor = lastOverlap + 1;
        int previousIndex = lastOverlap;
        while (cursor < sortedWords.size()) {
            SourceDialogueWord previous = sortedWords.get(previousIndex);
            SourceDialogueWord next = sortedWords.get(cursor);
            double gap = Math.max(0.0, next.startTimeSeconds() - previous.endTimeSeconds());
            if (gap > maxConnectedWordGapSeconds
                    || next.startTimeSeconds() > originalEnd + maxBoundaryExtensionSeconds) {
                break;
            }
            refinedEnd = Math.max(
                    refinedEnd,
                    Math.min(
                            originalEnd + maxBoundaryExtensionSeconds,
                            next.endTimeSeconds()
                    )
            );
            previousIndex = cursor;
            cursor++;
        }

        refinedStart = roundMillis(refinedStart);
        refinedEnd = roundMillis(refinedEnd);

        if (Math.abs(refinedStart - originalStart) < 0.001
                && Math.abs(refinedEnd - originalEnd) < 0.001) {
            return scene;
        }

        return scene.withResolvedSourceTiming(
                refinedStart,
                refinedEnd,
                scene.freezeTimeSeconds()
        );
    }

    List<SourceDialogueWord> selectSourceDialogueWords(
            List<SourceDialogueWord> episodeWords,
            List<CreativeScene> scenes
    ) {
        if (episodeWords == null || episodeWords.isEmpty()
                || scenes == null || scenes.isEmpty()) {
            return List.of();
        }

        List<SourceDialogueWord> selected = episodeWords.stream()
                .filter(word -> scenes.stream().anyMatch(scene ->
                        scene != null
                                && "PLAY_SOURCE".equals(scene.type())
                                && scene.sourceStartTimeSeconds() != null
                                && scene.sourceEndTimeSeconds() != null
                                && word.endTimeSeconds() > scene.sourceStartTimeSeconds()
                                && word.startTimeSeconds() < scene.sourceEndTimeSeconds()
                ))
                .sorted(Comparator
                        .comparingDouble(SourceDialogueWord::startTimeSeconds)
                        .thenComparingDouble(SourceDialogueWord::endTimeSeconds))
                .toList();

        List<SourceDialogueWord> reindexed = new ArrayList<>(selected.size());
        for (int index = 0; index < selected.size(); index++) {
            SourceDialogueWord word = selected.get(index);
            reindexed.add(new SourceDialogueWord(
                    index,
                    word.text(),
                    word.startTimeSeconds(),
                    word.endTimeSeconds(),
                    word.confidence(),
                    word.verified()
            ));
        }
        return List.copyOf(reindexed);
    }

    private double roundMillis(double value) {
        return Math.round(value * 1000.0) / 1000.0;
    }

    private boolean isBlank(
            String value
    ) {

        return value == null
                || value.isBlank();
    }
}
