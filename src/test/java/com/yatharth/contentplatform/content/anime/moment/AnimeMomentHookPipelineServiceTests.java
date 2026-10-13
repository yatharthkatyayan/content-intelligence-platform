package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.moment.CandidateMomentFinder;
import com.yatharth.contentplatform.content.moment.CandidateMomentResult;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialMaterializer;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryBeat;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.*;

class AnimeMomentHookPipelineServiceTests {

    @Test
    void animeCreatorNarrationUsesMeasuredFasterRateWithoutChangingSourceAudio() {
        // Only generated narration is accelerated by the anime pipeline.
        // PLAY_SOURCE retains 1.0x native dubbed source sound in the renderer.
        assertThat(AnimeMomentHookPipelineService.MOMENT_HOOK_NARRATION_PLAYBACK_RATE)
                .isEqualTo(1.5);
    }

    @Test
    void selectedCandidateFullWindowIsPropagatedRegardlessOfStrategyFocus() {
        AnimeMomentHookPipelineService service = new AnimeMomentHookPipelineService(
                null, null, null, null, null, null, null, null, null, null, null, null, null, null, null,
                null);

        CandidateMoment selectedCandidate = new CandidateMoment(
                List.of(2209L, 2210L, 2211L, 2212L),
                "full payoff",
                "hype",
                95
        );

        List<SourceSegment> episode = List.of(
                segment(2208L, 0),
                segment(2209L, 1),
                segment(2210L, 2),
                segment(2211L, 3),
                segment(2212L, 4),
                segment(2213L, 5)
        );

        List<SourceSegment> selected = service.selectCandidateSegments(
                episode,
                selectedCandidate
        );

        assertThat(selected)
                .extracting(SourceSegment::getId)
                .containsExactly(2209L, 2210L, 2211L, 2212L);
    }

    @Test
    void storyCompressionRangeIncludesAllTranscriptSegmentsBetweenPlannedBoundaries() {
        AnimeMomentHookPipelineService service = service();

        List<SourceSegment> episode = List.of(
                segment(2207L, 0),
                segment(2208L, 1),
                segment(2209L, 2),
                segment(2210L, 3),
                segment(2211L, 4),
                segment(2212L, 5),
                segment(2213L, 6)
        );

        AnimeMomentHookStoryPlan storyPlan = new AnimeMomentHookStoryPlan(
                2208L,
                2212L,
                "setup through payoff",
                List.of(
                        new AnimeMomentHookStoryBeat(
                                0,
                                "SOURCE_ANCHOR",
                                "SETUP",
                                2208L,
                                2209L,
                                "weapon-name setup",
                                "preserve original dialogue"
                        ),
                        new AnimeMomentHookStoryBeat(
                                1,
                                "COMPRESSIBLE_GAP",
                                "CONNECTIVE",
                                2210L,
                                2210L,
                                "movement into the clash",
                                "compress with narration"
                        ),
                        new AnimeMomentHookStoryBeat(
                                2,
                                "SOURCE_ANCHOR",
                                "PAYOFF",
                                2211L,
                                2212L,
                                "impact and explanation",
                                "preserve source audio"
                        )
                )
        );

        assertThat(service.selectStoryRangeSegments(episode, storyPlan))
                .extracting(SourceSegment::getId)
                .containsExactly(2208L, 2209L, 2210L, 2211L, 2212L);
    }



    @Test
    void sourceDialogueWordsAreLimitedToPlaySourceRanges() {
        AnimeMomentHookPipelineService service = service();

        List<SourceDialogueWord> episodeWords = List.of(
                new SourceDialogueWord(0, "before", 9.0, 9.5, 0.9),
                new SourceDialogueWord(1, "Nozarashi", 10.2, 10.8, 0.99),
                new SourceDialogueWord(2, "impact", 14.2, 14.6, 0.98),
                new SourceDialogueWord(3, "after", 20.0, 20.5, 0.9)
        );

        List<CreativeScene> scenes = List.of(
                scene(0, "NARRATION_OVER_SOURCE", 3, 9.0, 12.0),
                scene(1, "PLAY_SOURCE", 5, 10.0, 15.0)
        );

        assertThat(service.selectSourceDialogueWords(episodeWords, scenes))
                .extracting(SourceDialogueWord::text)
                .containsExactly("Nozarashi", "impact");
    }


    @Test
    void mergesWindowWordsIntoOneAbsoluteTimelineAndReindexesThem() {
        AnimeMomentHookPipelineService service = service();

        var first = new com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot(
                85L, "source", "config", 100.0, 120.0, 1, "en", "WHISPER_X", "large-v3", "",
                List.of(
                        new SourceDialogueWord(0, "one", 101.0, 101.4, 0.9),
                        new SourceDialogueWord(1, "two", 102.0, 102.4, 0.9)
                )
        );
        var second = new com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot(
                85L, "source", "config", 119.0, 140.0, 1, "en", "WHISPER_X", "large-v3", "",
                List.of(
                        new SourceDialogueWord(0, "two", 102.0, 102.4, 0.9),
                        new SourceDialogueWord(1, "three", 121.0, 121.5, 0.9)
                )
        );

        assertThat(service.mergeTranscriptWords(List.of(first, second)))
                .extracting(SourceDialogueWord::wordIndex, SourceDialogueWord::text)
                .containsExactly(
                        org.assertj.core.groups.Tuple.tuple(0, "one"),
                        org.assertj.core.groups.Tuple.tuple(1, "two"),
                        org.assertj.core.groups.Tuple.tuple(2, "three")
                );
    }

    @Test
    void fuzzyDeduplicatesOverlappingWhisperChunksAndKeepsHigherConfidenceWord() {
        AnimeMomentHookPipelineService service = service();

        var first = new com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot(
                85L, "source", "config", 1350.0, 1410.0, 1, "en", "WHISPER_X", "distil-large-v3", "",
                List.of(
                        new SourceDialogueWord(0, "to", 1398.757, 1398.917, 0.906),
                        new SourceDialogueWord(1, "feel", 1398.957, 1399.177, 0.660),
                        new SourceDialogueWord(2, "despair", 1399.206, 1399.807, 0.880)
                )
        );

        var second = new com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot(
                85L, "source", "config", 1404.0, 1464.0, 1, "en", "WHISPER_X", "distil-large-v3", "",
                List.of(
                        new SourceDialogueWord(0, "to", 1398.798, 1398.918, 0.718),
                        new SourceDialogueWord(1, "I", 1398.946, 1398.966, 0.001),
                        new SourceDialogueWord(2, "feel", 1398.978, 1399.178, 0.457),
                        new SourceDialogueWord(3, "despair", 1399.218, 1399.838, 0.553)
                )
        );

        List<SourceDialogueWord> merged =
                service.mergeTranscriptWords(
                        List.of(first, second)
                );

        assertThat(merged)
                .extracting(SourceDialogueWord::text)
                .containsExactly(
                        "to",
                        "feel",
                        "despair"
                );

        assertThat(merged.get(0).confidence())
                .isEqualTo(0.906);

        assertThat(merged.get(1).confidence())
                .isEqualTo(0.660);

        assertThat(merged.get(2).confidence())
                .isEqualTo(0.880);

        assertThat(merged)
                .extracting(SourceDialogueWord::wordIndex)
                .containsExactly(0, 1, 2);
    }

    @Test
    void refinesPlaySourceEndUsingConnectedDubWordsWithoutTouchingNarration() {
        AnimeMomentHookPipelineService service = service();

        List<CreativeScene> scenes = List.of(
                scene(0, "PLAY_SOURCE", 5, 100.0, 105.0),
                scene(1, "NARRATION", 3, null, null)
        );
        List<SourceDialogueWord> words = List.of(
                new SourceDialogueWord(0, "this", 103.5, 104.0, 0.99),
                new SourceDialogueWord(1, "keeps", 104.2, 104.7, 0.99),
                new SourceDialogueWord(2, "going", 105.1, 105.6, 0.99),
                new SourceDialogueWord(3, "after", 105.8, 106.3, 0.99),
                new SourceDialogueWord(4, "pause", 108.0, 108.4, 0.99)
        );

        List<CreativeScene> refined = service.refinePlaySourceBoundaries(scenes, words);

        assertThat(refined.get(0).sourceStartTimeSeconds()).isEqualTo(100.0);
        assertThat(refined.get(0).sourceEndTimeSeconds()).isEqualTo(106.3);
        assertThat(refined.get(1)).isEqualTo(scenes.get(1));
    }


    @Test
    void editorialBoundaryRefinementNeverEscapesAuthoritativeSourceRegion() {
        AnimeMomentHookPipelineService service = service();

        List<CreativeScene> scenes = List.of(
                scene(0, "PLAY_SOURCE", 3, 11.0, 14.0)
        );

        List<SourceDialogueWord> words = List.of(
                new SourceDialogueWord(0, "before", 9.4, 10.2, 0.99),
                new SourceDialogueWord(1, "inside", 10.3, 13.8, 0.99),
                new SourceDialogueWord(2, "after", 14.2, 15.7, 0.99)
        );

        var timeline = new com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeTimeline(
                0,
                "candidate-1",
                "source",
                "context",
                "anime-moment-hook-editorial-v1",
                "anime-moment-hook-editorial-script-v1",
                "gpt-5.6-sol",
                30,
                10.0,
                15.0,
                List.of(
                        new com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeTimeline.Unit(
                                0,
                                "SOURCE_AUDIO_REGION",
                                "PLAY_SOURCE",
                                null,
                                "setup",
                                null,
                                null,
                                10.0,
                                15.0,
                                5.0,
                                true,
                                null,
                                false,
                                List.of(1L),
                                "EXACT_GPT_ANCHOR_REGION",
                                "SELECT_STRONGEST_SUBCLIP_WITHIN_REGION_PRESERVE_SOURCE_AUDIO",
                                null,
                                "preserve setup",
                                "SETUP",
                                "REQUIRED",
                                true,
                                true
                        )
                )
        );

        List<CreativeScene> refined =
                service.refinePlaySourceBoundariesWithinEditorialTimeline(
                        scenes,
                        words,
                        timeline
                );

        assertThat(refined.getFirst().sourceStartTimeSeconds()).isGreaterThanOrEqualTo(10.0);
        assertThat(refined.getFirst().sourceEndTimeSeconds()).isLessThanOrEqualTo(15.0);
    }

    @Test
    void executablePlanDurationUsesNormalizedSourceRangesInsteadOfAiEstimate() {
        AnimeMomentHookPipelineService service = service();

        CreativeRenderRequest request = new CreativeRenderRequest(
                "local-media:///episode.mkv",
                List.of(
                        scene(0, "NARRATION", 5, null, null),
                        scene(1, "PLAY_SOURCE", 20, 1331.0, 1375.0),
                        scene(2, "NARRATION_OVER_SOURCE", 5, 1375.0, 1380.0),
                        scene(3, "PLAY_SOURCE", 8, 1380.0, 1388.0),
                        scene(4, "NARRATION_OVER_SOURCE", 7, 1388.0, 1395.0),
                        scene(5, "PLAY_SOURCE", 19, 1398.0, 1417.0),
                        scene(6, "END", 5, null, null)
                ),
                "content-85-moment-hook-v3.mp4",
                "FIT_BLUR",
                "FIT_BLUR",
                "24000/1001",
                1.5
        );

        CreativePlan executable =
                service.buildExecutableCreativePlan(request);

        assertThat(executable.estimatedDurationSeconds())
                .isEqualTo(93);
        assertThat(executable.scenes())
                .isEqualTo(request.scenes());
    }

    @Test
    void executablePlanRejectsActualNormalizedDurationAboveAnimeMaximum() {
        AnimeMomentHookPipelineService service = service();

        CreativeRenderRequest request = new CreativeRenderRequest(
                "local-media:///episode.mkv",
                List.of(
                        scene(0, "PLAY_SOURCE", 100, 0.0, 100.0),
                        scene(1, "PLAY_SOURCE", 81, 100.0, 181.0)
                ),
                "content-85-moment-hook-v3.mp4",
                "FIT_BLUR",
                "FIT_BLUR",
                "24000/1001",
                1.5
        );

        assertThatThrownBy(
                () -> service.buildExecutableCreativePlan(request)
        ).hasMessageContaining(
                "exceeds 180 seconds after normalization"
        );
    }

    @Test
    void narrationOverSourceUsesPlannedNarrationDurationNotWholeVisualWindow() {
        AnimeMomentHookPipelineService service = service();

        CreativeScene scene =
                scene(
                        0,
                        "NARRATION_OVER_SOURCE",
                        5,
                        100.0,
                        110.0
                );

        assertThat(
                service.executableSceneDurationSeconds(scene)
        ).isEqualTo(5.0);
    }



    @Test
    void externalCandidateStrategyBypassesLegacyStrategistAndKeepsEditorialDecisions() {
        var strategist =
                mock(com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategist.class);

        AnimeMomentHookPipelineService service =
                new AnimeMomentHookPipelineService(
                        null, null, null, strategist, null, null, null,
                        null, null, null, null, null, null, null, null,
                        null);

        CandidateMoment candidate =
                new CandidateMoment(
                        List.of(10L, 11L),
                        "why",
                        "HYPE",
                        null
                );

        var editorial =
                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Candidate(
                        "gpt-key",
                        "title",
                        "GPT hook",
                        0.0,
                        20.0,
                        "GPT story summary",
                        "HYPE",
                        "GPT why this works",
                        90,
                        List.of(
                                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Anchor(
                                        "setup",
                                        "SETUP",
                                        0.0,
                                        5.0,
                                        "setup description",
                                        "REQUIRED",
                                        true,
                                        true
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Anchor(
                                        "payoff",
                                        "PAYOFF",
                                        10.0,
                                        20.0,
                                        "payoff description",
                                        "REQUIRED",
                                        true,
                                        true
                                )
                        ),
                        List.of(),
                        List.of("setup", "payoff")
                );

        AnimeMomentHookCandidateDefinition definition =
                new AnimeMomentHookCandidateDefinition(
                        0,
                        "gpt-key",
                        candidate,
                        null,
                        editorial,
                        "source",
                        "context",
                        "gpt-5.6-sol"
                );

        var strategy =
                service.strategyForCandidateDefinition(
                        null,
                        List.of(),
                        definition
                );

        assertThat(strategy.hook()).isEqualTo("GPT hook");
        assertThat(strategy.coreFact()).isEqualTo("GPT story summary");
        assertThat(strategy.retentionStyle()).isEqualTo("HYPE");
        assertThat(strategy.endingStyle()).isEqualTo("PAYOFF_LINE");
        assertThat(strategy.selectedSegmentIds()).containsExactly(10L, 11L);

        verifyNoInteractions(strategist);
    }

    @Test
    void descriptiveExternalEditorialAngleDerivesLegacyRetentionStyleFromFinalAnchor() {
        var strategist =
                mock(com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategist.class);

        AnimeMomentHookPipelineService service =
                new AnimeMomentHookPipelineService(
                        null, null, null, strategist, null, null, null,
                        null, null, null, null, null, null, null, null,
                        null);

        CandidateMoment candidate =
                new CandidateMoment(
                        List.of(10L, 11L),
                        "why",
                        "angle",
                        null
                );

        var editorial =
                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Candidate(
                        "strongest-to-fushiguro-cliffhanger",
                        "title",
                        "GPT hook",
                        0.0,
                        20.0,
                        "GPT story summary",
                        "Build the Short around escalating threat: mission briefing -> confidence -> attack -> active pursuit -> reveal.",
                        "GPT why this works",
                        120,
                        List.of(
                                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Anchor(
                                        "setup",
                                        "SETUP",
                                        0.0,
                                        5.0,
                                        "setup description",
                                        "REQUIRED",
                                        true,
                                        true
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Anchor(
                                        "payoff",
                                        "CLIFFHANGER",
                                        10.0,
                                        20.0,
                                        "Fushiguro payoff",
                                        "REQUIRED",
                                        true,
                                        true
                                )
                        ),
                        List.of(),
                        List.of("setup", "payoff")
                );

        AnimeMomentHookCandidateDefinition definition =
                new AnimeMomentHookCandidateDefinition(
                        0,
                        "strongest-to-fushiguro-cliffhanger",
                        candidate,
                        null,
                        editorial,
                        "source",
                        "context",
                        "gpt-5.6-sol"
                );

        var strategy =
                service.strategyForCandidateDefinition(
                        null,
                        List.of(),
                        definition
                );

        assertThat(strategy.retentionStyle()).isEqualTo("MYSTERY");
        assertThat(strategy.endingStyle()).isEqualTo("CLIFFHANGER");
        assertThat(strategy.creativeAngle())
                .contains("Build the Short around escalating threat");

        verifyNoInteractions(strategist);
    }

    @Test
    void externalStoryPlanBypassesLegacyStoryPlanner() {
        var storyPlanner =
                mock(com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlanner.class);

        AnimeMomentHookPipelineService service =
                new AnimeMomentHookPipelineService(
                        null, null, null, null, storyPlanner, null, null,
                        null, null, null, null, null, null, null, null,
                        null);

        CandidateMoment candidate =
                new CandidateMoment(
                        List.of(10L),
                        "reason",
                        "angle",
                        null
                );

        AnimeMomentHookStoryPlan editorialPlan =
                new AnimeMomentHookStoryPlan(
                        10L,
                        12L,
                        "GPT story",
                        List.of()
                );

        AnimeMomentHookStoryPlan resolved =
                service.resolveStoryPlan(
                        null,
                        List.of(),
                        candidate,
                        null,
                        editorialPlan
                );

        assertThat(resolved).isSameAs(editorialPlan);
        verifyNoInteractions(storyPlanner);
    }

    @Test
    void legacyStoryPlanStillUsesStoryPlanner() {
        var storyPlanner =
                mock(com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlanner.class);

        AnimeMomentHookPipelineService service =
                new AnimeMomentHookPipelineService(
                        null, null, null, null, storyPlanner, null, null,
                        null, null, null, null, null, null, null, null,
                        null);

        SourceContent source = animeSource(86L);
        CandidateMoment candidate =
                new CandidateMoment(
                        List.of(10L),
                        "reason",
                        "angle",
                        90
                );
        List<SourceSegment> segments =
                List.of(timedSegment(10L, 0, 0, 5));

        var strategy =
                new com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy(
                        "MOMENT_HOOK",
                        0,
                        List.of(10L),
                        "fact",
                        "hook",
                        List.of("beat"),
                        "angle",
                        "question",
                        "HYPE",
                        "PAYOFF",
                        "significance",
                        "close"
                );

        AnimeMomentHookStoryPlan planned =
                new AnimeMomentHookStoryPlan(
                        10L,
                        10L,
                        "legacy",
                        List.of()
                );

        when(storyPlanner.plan(source, segments, candidate, strategy))
                .thenReturn(planned);

        assertThat(service.resolveStoryPlan(
                source,
                segments,
                candidate,
                strategy,
                null
        )).isSameAs(planned);

        verify(storyPlanner).plan(source, segments, candidate, strategy);
    }

    @Test
    void externalModeUsesPersistedEditorialCandidatesAndBypassesCandidateFinder() {
        SourceContentRepository sourceRepository = mock(SourceContentRepository.class);
        SourceSegmentationService segmentationService = mock(SourceSegmentationService.class);
        CandidateMomentFinder candidateFinder = mock(CandidateMomentFinder.class);
        AnimeMomentHookEditorialMaterializer materializer =
                mock(AnimeMomentHookEditorialMaterializer.class);

        SourceContent source = animeSource(86L);
        List<SourceSegment> segments = List.of(
                timedSegment(1L, 0, 0, 5),
                timedSegment(2L, 1, 5, 10)
        );

        CandidateMoment editorialCandidate =
                new CandidateMoment(
                        List.of(1L, 2L),
                        "GPT why",
                        "HYPE",
                        null
                );

        AnimeMomentHookCandidateDefinition definition =
                new AnimeMomentHookCandidateDefinition(
                        0,
                        "gpt-candidate",
                        editorialCandidate,
                        null,
                        null,
                        "source",
                        "context",
                        "gpt-5.6-sol"
                );

        when(sourceRepository.findById(86L))
                .thenReturn(java.util.Optional.of(source));
        when(segmentationService.segment(86L))
                .thenReturn(segments);
        when(materializer.usesExternalEditorial()).thenReturn(true);
        when(materializer.materialize(86L, segments))
                .thenReturn(List.of(definition));

        AnimeMomentHookPipelineService service =
                new AnimeMomentHookPipelineService(
                        sourceRepository,
                        segmentationService,
                        candidateFinder,
                        null,
                        null,
                        null,
                        null,
                        null,
                        null,
                        null,
                        null,
                        null,
                        materializer,
                        null, null,
                        null);

        assertThat(service.discoverCandidateDefinitions(86L))
                .containsExactly(definition);

        verify(materializer).materialize(86L, segments);
        verifyNoInteractions(candidateFinder);
    }

    @Test
    void nonExternalModeKeepsLegacyCandidateFinderBehavior() {
        SourceContentRepository sourceRepository = mock(SourceContentRepository.class);
        SourceSegmentationService segmentationService = mock(SourceSegmentationService.class);
        CandidateMomentFinder candidateFinder = mock(CandidateMomentFinder.class);
        AnimeMomentHookEditorialMaterializer materializer =
                mock(AnimeMomentHookEditorialMaterializer.class);

        SourceContent source = animeSource(86L);
        List<SourceSegment> segments = List.of(
                timedSegment(1L, 0, 0, 5),
                timedSegment(2L, 1, 5, 10)
        );

        CandidateMoment candidate =
                new CandidateMoment(
                        List.of(1L, 2L),
                        "legacy",
                        "angle",
                        90
                );

        when(sourceRepository.findById(86L))
                .thenReturn(java.util.Optional.of(source));
        when(segmentationService.segment(86L))
                .thenReturn(segments);
        when(materializer.usesExternalEditorial()).thenReturn(false);
        when(candidateFinder.find(source, segments))
                .thenReturn(new CandidateMomentResult(List.of(candidate)));

        AnimeMomentHookPipelineService service =
                new AnimeMomentHookPipelineService(
                        sourceRepository,
                        segmentationService,
                        candidateFinder,
                        null,
                        null,
                        null,
                        null,
                        null,
                        null,
                        null,
                        null,
                        null,
                        materializer,
                        null, null,
                        null);

        List<AnimeMomentHookCandidateDefinition> result =
                service.discoverCandidateDefinitions(86L);

        assertThat(result).hasSize(1);
        assertThat(result.getFirst().candidate()).isEqualTo(candidate);
        assertThat(result.getFirst().externalEditorial()).isFalse();

        verify(candidateFinder).find(source, segments);
        verify(materializer, never()).materialize(anyLong(), anyList());
    }

    @Test
    void externalScriptBypassesLegacyScriptWriter() {
        var legacyWriter =
                mock(com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScriptWriter.class);
        var externalScriptMaterializer =
                mock(com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterializer.class);

        var editorialCandidate =
                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Candidate(
                        "gpt-candidate",
                        "Title",
                        "Candidate hook",
                        0.0,
                        20.0,
                        "Story",
                        "HYPE",
                        "Why",
                        90,
                        List.of(
                                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Anchor(
                                        "setup", "SETUP", 0.0, 5.0, "Setup", "REQUIRED", true, true
                                )
                        ),
                        List.of(),
                        List.of("setup")
                );

        var definition =
                new AnimeMomentHookCandidateDefinition(
                        0,
                        "gpt-candidate",
                        new CandidateMoment(List.of(10L), "Why", "HYPE", null),
                        new AnimeMomentHookStoryPlan(10L, 10L, "Story", List.of()),
                        editorialCandidate,
                        "source",
                        "context",
                        "gpt-5.6-sol"
                );

        var materializedScript =
                new com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript(
                        "Title",
                        "External hook narration",
                        List.of("External middle narration"),
                        "",
                        9
                );

        when(externalScriptMaterializer.materialize(86L, definition))
                .thenReturn(
                        new com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterialization(
                                0,
                                "gpt-candidate",
                                "source",
                                "context",
                                "anime-moment-hook-editorial-v1",
                                "anime-moment-hook-editorial-script-v1",
                                "gpt-5.6-sol",
                                90,
                                materializedScript,
                                null
                        )
                );

        AnimeMomentHookPipelineService service =
                new AnimeMomentHookPipelineService(
                        null, null, null, null, null, legacyWriter, null,
                        null, null, null, null, null, null, externalScriptMaterializer, null,
                        null);

        var resolved =
                service.resolveScript(
                        86L,
                        null,
                        List.of(),
                        List.of(),
                        null,
                        definition.storyPlan(),
                        definition
                );

        assertThat(resolved).isSameAs(materializedScript);
        verify(externalScriptMaterializer).materialize(86L, definition);
        verifyNoInteractions(legacyWriter);
    }

    @Test
    void nonExternalScriptStillUsesLegacyScriptWriter() {
        var legacyWriter =
                mock(com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScriptWriter.class);
        var externalScriptMaterializer =
                mock(com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterializer.class);

        SourceContent source = animeSource(86L);
        List<SourceSegment> episode = List.of(timedSegment(10L, 0, 0, 5));
        var strategy =
                new com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy(
                        "MOMENT_HOOK", 0, List.of(10L), "fact", "hook",
                        List.of("beat"), "angle", "question", "HYPE",
                        "PAYOFF_LINE", "significance", "close"
                );
        var storyPlan =
                new AnimeMomentHookStoryPlan(
                        10L, 10L, "Story", List.of()
                );
        var definition =
                AnimeMomentHookCandidateDefinition.legacy(
                        0,
                        new CandidateMoment(List.of(10L), "reason", "angle", 90)
                );
        var legacyScript =
                new com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript(
                        "Legacy",
                        "Hook",
                        List.of("Narration"),
                        "Close",
                        5
                );

        when(legacyWriter.write(
                source,
                episode,
                episode,
                strategy,
                storyPlan
        )).thenReturn(legacyScript);

        AnimeMomentHookPipelineService service =
                new AnimeMomentHookPipelineService(
                        null, null, null, null, null, legacyWriter, null,
                        null, null, null, null, null, null, externalScriptMaterializer, null,
                        null);

        assertThat(service.resolveScript(
                86L,
                source,
                episode,
                episode,
                strategy,
                storyPlan,
                definition
        )).isSameAs(legacyScript);

        verify(legacyWriter).write(
                source,
                episode,
                episode,
                strategy,
                storyPlan
        );
        verifyNoInteractions(externalScriptMaterializer);
    }


    @Test
    void materializedCreativeTimelinesUsePersistedExternalScriptWithoutCallingCreativeDirector() {
        SourceContentRepository sourceRepository = mock(SourceContentRepository.class);
        SourceSegmentationService segmentationService = mock(SourceSegmentationService.class);
        AnimeMomentHookEditorialMaterializer editorialMaterializer =
                mock(AnimeMomentHookEditorialMaterializer.class);
        var scriptMaterializer =
                mock(com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterializer.class);
        var creativeDirector =
                mock(com.yatharth.contentplatform.content.anime.moment.creative.AnimeMomentHookCreativeDirector.class);

        SourceContent source = animeSource(86L);
        List<SourceSegment> segments = List.of(
                timedSegment(1L, 0, 0, 5),
                timedSegment(2L, 1, 5, 10),
                timedSegment(3L, 2, 10, 20)
        );

        var editorialCandidate =
                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Candidate(
                        "candidate-1",
                        "Title",
                        "Hook",
                        0.0,
                        20.0,
                        "Story",
                        "HYPE",
                        "Why",
                        90,
                        List.of(
                                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Anchor(
                                        "setup", "SETUP", 0.0, 5.0, "Setup", "REQUIRED", true, true
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Anchor(
                                        "payoff", "PAYOFF", 10.0, 20.0, "Payoff", "REQUIRED", true, true
                                )
                        ),
                        List.of(
                                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.CompressibleSection(
                                        "setup", "payoff", "Bridge"
                                )
                        ),
                        List.of("setup", "payoff")
                );

        AnimeMomentHookCandidateDefinition definition =
                new AnimeMomentHookCandidateDefinition(
                        0,
                        "candidate-1",
                        new CandidateMoment(List.of(1L, 2L, 3L), "why", "HYPE", null),
                        new AnimeMomentHookStoryPlan(1L, 3L, "Story", List.of()),
                        editorialCandidate,
                        "source",
                        "context",
                        "gpt-5.6-sol"
                );

        var editorialScript =
                new com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptSubmission(
                        "source",
                        "context",
                        "candidate-1",
                        "Title",
                        "Opening",
                        "No spoilers",
                        90,
                        List.of(
                                new com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptSubmission.Beat(
                                        0, "SOURCE_AUDIO", "setup", null, null, null, "Play setup"
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptSubmission.Beat(
                                        1, "NARRATION", null, "setup", "payoff", "Bridge narration", "Bridge"
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptSubmission.Beat(
                                        2, "SOURCE_AUDIO", "payoff", null, null, null, "Play payoff"
                                )
                        ),
                        "End on source"
                );

        var scriptResult =
                new com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterialization(
                        0,
                        "candidate-1",
                        "source",
                        "context",
                        "anime-moment-hook-editorial-v1",
                        "anime-moment-hook-editorial-script-v1",
                        "gpt-5.6-sol",
                        90,
                        new com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript(
                                "Title", "", List.of("Bridge narration"), "", 3
                        ),
                        editorialScript
                );

        when(sourceRepository.findById(86L))
                .thenReturn(java.util.Optional.of(source));
        when(segmentationService.segment(86L))
                .thenReturn(segments);
        when(editorialMaterializer.usesExternalEditorial()).thenReturn(true);
        when(editorialMaterializer.materialize(86L, segments))
                .thenReturn(List.of(definition));
        when(scriptMaterializer.materialize(86L, definition))
                .thenReturn(scriptResult);

        AnimeMomentHookPipelineService service =
                new AnimeMomentHookPipelineService(
                        sourceRepository,
                        segmentationService,
                        null,
                        null,
                        null,
                        null,
                        creativeDirector,
                        null,
                        null,
                        null,
                        null,
                        null,
                        editorialMaterializer,
                        scriptMaterializer, null,
                        null);

        var timelines = service.materializeEditorialCreativeTimelines(86L);

        assertThat(timelines).hasSize(1);
        assertThat(timelines.getFirst().candidateKey()).isEqualTo("candidate-1");
        assertThat(timelines.getFirst().units())
                .extracting(com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeTimeline.Unit::type)
                .containsExactly(
                        "SOURCE_AUDIO_REGION",
                        "NARRATION_REGION",
                        "SOURCE_AUDIO_REGION"
                );

        verify(scriptMaterializer).materialize(86L, definition);
        verifyNoInteractions(creativeDirector);
    }


    @Test
    void materializedCreativePlansUseConstrainedCreativeDirectorOnAuthoritativeTimeline() {
        SourceContentRepository sourceRepository = mock(SourceContentRepository.class);
        SourceSegmentationService segmentationService = mock(SourceSegmentationService.class);
        AnimeMomentHookEditorialMaterializer editorialMaterializer =
                mock(AnimeMomentHookEditorialMaterializer.class);
        var scriptMaterializer =
                mock(com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterializer.class);
        var creativeDirector =
                mock(com.yatharth.contentplatform.content.anime.moment.creative.AnimeMomentHookCreativeDirector.class);

        SourceContent source = animeSource(86L);
        List<SourceSegment> segments = List.of(
                timedSegment(1L, 0, 0, 5),
                timedSegment(2L, 1, 5, 10),
                timedSegment(3L, 2, 10, 20)
        );

        var editorialCandidate =
                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Candidate(
                        "candidate-1", "Title", "Hook", 0.0, 20.0,
                        "Story", "HYPE", "Why", 20,
                        List.of(
                                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Anchor(
                                        "setup", "SETUP", 0.0, 5.0, "Setup", "REQUIRED", true, true
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Anchor(
                                        "payoff", "PAYOFF", 10.0, 20.0, "Payoff", "REQUIRED", true, true
                                )
                        ),
                        List.of(
                                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.CompressibleSection(
                                        "setup", "payoff", "Bridge"
                                )
                        ),
                        List.of("setup", "payoff")
                );

        AnimeMomentHookCandidateDefinition definition =
                new AnimeMomentHookCandidateDefinition(
                        0,
                        "candidate-1",
                        new CandidateMoment(List.of(1L, 2L, 3L), "why", "HYPE", null),
                        new AnimeMomentHookStoryPlan(1L, 3L, "Story", List.of()),
                        editorialCandidate,
                        "source",
                        "context",
                        "gpt-5.6-sol"
                );

        var editorialScript =
                new com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptSubmission(
                        "source", "context", "candidate-1", "Title", "Opening", "No spoilers", 20,
                        List.of(
                                new com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptSubmission.Beat(
                                        0, "SOURCE_AUDIO", "setup", null, null, null, "Play setup"
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptSubmission.Beat(
                                        1, "NARRATION", null, "setup", "payoff", "Bridge narration", "Bridge"
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptSubmission.Beat(
                                        2, "SOURCE_AUDIO", "payoff", null, null, null, "Play payoff"
                                )
                        ),
                        "End on source"
                );

        var materializedScript =
                new com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript(
                        "Title", "", List.of("Bridge narration"), "", 3
                );

        var scriptResult =
                new com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterialization(
                        0, "candidate-1", "source", "context",
                        "anime-moment-hook-editorial-v1",
                        "anime-moment-hook-editorial-script-v1",
                        "gpt-5.6-sol", 20, materializedScript, editorialScript
                );

        var selection =
                new com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeSelectionPlan(
                        List.of(
                                new com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        0, 0.0, 4.0, null, "FIT_BLUR", "setup"
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        1, 5.0, 8.0, null, "PORTRAIT_CENTER", "bridge"
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        2, 10.0, 15.0, null, "FIT_BLUR", "payoff"
                                )
                        )
                );

        CreativePlan selectedPlan = new CreativePlan(
                12,
                List.of(scene(0, "PLAY_SOURCE", 4, 0.0, 4.0))
        );

        when(sourceRepository.findById(86L)).thenReturn(java.util.Optional.of(source));
        when(segmentationService.segment(86L)).thenReturn(segments);
        when(editorialMaterializer.usesExternalEditorial()).thenReturn(true);
        when(editorialMaterializer.materialize(86L, segments)).thenReturn(List.of(definition));
        when(scriptMaterializer.materialize(86L, definition)).thenReturn(scriptResult);
        when(creativeDirector.directEditorialTimeline(
                eq(source),
                anyList(),
                any(),
                eq(materializedScript),
                eq(definition.storyPlan()),
                any(com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeTimeline.class),
                anyList()
        )).thenReturn(
                new com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeSelectionResult(
                        selection,
                        selectedPlan
                )
        );

        AnimeMomentHookPipelineService service =
                new AnimeMomentHookPipelineService(
                        sourceRepository,
                        segmentationService,
                        null,
                        null,
                        null,
                        null,
                        creativeDirector,
                        null,
                        null,
                        null,
                        null,
                        null,
                        editorialMaterializer,
                        scriptMaterializer, null,
                        null);

        var materializedPlans = service.materializeEditorialCreativePlans(86L);
        var singleMaterializedPlan =
                service.materializeEditorialCreativePlan(86L, "candidate-1");

        assertThat(materializedPlans).hasSize(1);
        assertThat(materializedPlans.getFirst().candidateKey()).isEqualTo("candidate-1");
        assertThat(materializedPlans.getFirst().selection()).isSameAs(selection);
        assertThat(materializedPlans.getFirst().creativePlan()).isSameAs(selectedPlan);
        assertThat(singleMaterializedPlan.candidateKey()).isEqualTo("candidate-1");
        assertThat(singleMaterializedPlan.selection()).isSameAs(selection);
        assertThat(singleMaterializedPlan.creativePlan()).isSameAs(selectedPlan);

        verify(creativeDirector, times(2)).directEditorialTimeline(
                eq(source),
                anyList(),
                any(),
                eq(materializedScript),
                eq(definition.storyPlan()),
                any(com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeTimeline.class),
                anyList()
        );
        verify(creativeDirector, never()).direct(
                any(), anyList(), any(), any(), any(), anyList()
        );
    }

    @Test
    void finalEditorialPreviewUsesPersistedGptPlanWithoutCallingCreativeDirector() {
        SourceContentRepository sourceRepository = mock(SourceContentRepository.class);
        SourceSegmentationService segmentationService = mock(SourceSegmentationService.class);
        AnimeMomentHookEditorialMaterializer editorialMaterializer =
                mock(AnimeMomentHookEditorialMaterializer.class);
        var creativeDirector =
                mock(com.yatharth.contentplatform.content.anime.moment.creative.AnimeMomentHookCreativeDirector.class);
        var finalPlanService =
                mock(com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanService.class);

        SourceContent source = animeSource(86L);
        List<SourceSegment> segments = List.of(
                timedSegment(10L, 0, 0, 5),
                timedSegment(11L, 1, 5, 10),
                timedSegment(12L, 2, 10, 15)
        );
        CandidateMoment candidate = new CandidateMoment(
                List.of(10L, 11L, 12L),
                "candidate",
                "HYPE",
                98
        );
        var editorialCandidate =
                new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Candidate(
                        "candidate-1",
                        "title",
                        "hook",
                        0.0,
                        15.0,
                        "story",
                        "HYPE",
                        "why",
                        30,
                        List.of(),
                        List.of(),
                        List.of()
                );
        AnimeMomentHookCandidateDefinition definition =
                new AnimeMomentHookCandidateDefinition(
                        5,
                        "candidate-1",
                        candidate,
                        null,
                        editorialCandidate,
                        "source",
                        "context",
                        "gpt-5.6-sol"
                );

        var submission =
                new com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanSubmission(
                        "source",
                        "context",
                        "candidate-1",
                        30,
                        0.0,
                        15.0,
                        "self-contained story",
                        "revision",
                        List.of(
                                new com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                                        0, "SOURCE_AUDIO", 0.0, 5.0, null, null, null,
                                        "NORMAL", "FIT_BLUR", "setup"
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                                        1, "NARRATION_OVER_SOURCE", 5.0, 10.0, 7.5, 5, "bridge",
                                        "NORMAL", "FIT_BLUR", "bridge"
                                ),
                                new com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                                        2, "SOURCE_AUDIO", 10.0, 15.0, null, null, null,
                                        "NORMAL", "FIT_BLUR", "payoff"
                                )
                        )
                );
        var persisted =
                new com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanResponse(
                        86L,
                        "source",
                        "context",
                        "candidate-1",
                        "anime-moment-hook-editorial-v1",
                        "anime-moment-hook-editorial-script-v1",
                        com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanService.FINAL_PLAN_VERSION,
                        "gpt-5.6-sol",
                        "candidate-hash",
                        "script-hash",
                        30,
                        0.0,
                        15.0,
                        submission,
                        java.time.Instant.now(),
                        java.time.Instant.now()
                );

        when(sourceRepository.findById(86L)).thenReturn(java.util.Optional.of(source));
        when(segmentationService.segment(86L)).thenReturn(segments);
        when(editorialMaterializer.usesExternalEditorial()).thenReturn(true);
        when(editorialMaterializer.materialize(86L, segments)).thenReturn(List.of(definition));
        when(finalPlanService.getCurrent(86L, "candidate-1")).thenReturn(persisted);

        AnimeMomentHookPipelineService service =
                new AnimeMomentHookPipelineService(
                        sourceRepository,
                        segmentationService,
                        null,
                        null,
                        null,
                        null,
                        creativeDirector,
                        null,
                        null,
                        null,
                        null,
                        null,
                        editorialMaterializer,
                        null,
                        finalPlanService,
                        null);

        var preview = service.materializeFinalEditorialPlan(86L, "candidate-1");

        assertThat(preview.creativePlan().scenes())
                .extracting(CreativeScene::type)
                .containsExactly("PLAY_SOURCE", "NARRATION_OVER_SOURCE", "PLAY_SOURCE");
        verify(finalPlanService).getCurrent(86L, "candidate-1");
        verifyNoInteractions(creativeDirector);
    }

    private AnimeMomentHookPipelineService service() {
        return new AnimeMomentHookPipelineService(
                null, null, null, null, null, null, null, null, null, null, null, null, null, null, null,
                null);
    }

    private SourceContent animeSource(long id) {
        SourceContent source = new SourceContent();
        source.setId(id);
        source.setUrl("local-media:///episode.mkv");
        source.setTitle("episode");
        source.setExternalId("episode-" + id);
        return source;
    }

    private SourceSegment timedSegment(
            long id,
            int index,
            int start,
            int end
    ) {
        SourceSegment segment = segment(id, index);
        segment.setStartTimeSeconds(start);
        segment.setEndTimeSeconds(end);
        return segment;
    }

    private CreativeScene scene(
            int order,
            String type,
            int durationSeconds,
            Double start,
            Double end
    ) {
        return new CreativeScene(
                order,
                type,
                durationSeconds,
                List.of(),
                null,
                "PLAY_SOURCE".equals(type) ? "NONE" : "TEST",
                null,
                null,
                false,
                "NORMAL",
                null,
                null,
                null,
                null,
                start,
                end,
                null,
                null,
                null,
                null,
                null
        );
    }

    private SourceSegment segment(long id, int index) {
        SourceSegment segment = new SourceSegment();
        segment.setId(id);
        segment.setSegmentIndex(index);
        segment.setStartTimeSeconds(index * 5);
        segment.setEndTimeSeconds(index * 5 + 4);
        segment.setText("segment " + id);
        return segment;
    }

    @org.junit.jupiter.api.Test
    void cleanDialogueWordsRepairsStoryGroundedProperNouns() {
        var service = org.mockito.Mockito.mock(AnimeMomentHookPipelineService.class, org.mockito.Mockito.CALLS_REAL_METHODS);
        var word = new com.yatharth.contentplatform.content.moment.render.SourceDialogueWord(0, "Nosorashi!", 1.0, 1.5, 0.78);
        var segment = new com.yatharth.contentplatform.source.entity.SourceSegment();
        segment.setText("Drink Nozarashi. Kenpachi faces Hoffnung.");
        var strategy = new com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy(
                "MOMENT_HOOK", 0, java.util.List.of(), "Kenpachi releases Nozarashi", "Hook", java.util.List.of(),
                "Angle", "Question", "HYPE", "POWER_IMPLICATION", "Significance", "Close");
        var script = new com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript(
                "Nozarashi", "Hook", java.util.List.of("Kenpachi releases Nozarashi"), "Close", 5);
        var cleaned = service.cleanDialogueWords(java.util.List.of(word), java.util.List.of(segment), strategy, script);
        org.junit.jupiter.api.Assertions.assertEquals("Nozarashi!", cleaned.get(0).text());
    }

    @org.junit.jupiter.api.Test
    void verifiedFinalEditorialDialogueWordsUsesGptTextOnWhisperTiming() {
        var service = org.mockito.Mockito.mock(
                AnimeMomentHookPipelineService.class,
                org.mockito.Mockito.CALLS_REAL_METHODS
        );
        var verified = new com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                42,
                "they",
                "the",
                10.25,
                10.50,
                0.99,
                "Context resolves the article"
        );
        var sourceScene = new com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                0,
                "SOURCE_AUDIO",
                10.0,
                11.0,
                null,
                null,
                null,
                "NORMAL",
                "PORTRAIT_CENTER",
                "source",
                false,
                false,
                java.util.List.of(verified)
        );
        var plan = new com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanSubmission(
                "source",
                "context",
                "candidate",
                30,
                10.0,
                20.0,
                "summary",
                "reason",
                java.util.List.of(sourceScene)
        );

        var words = service.verifiedFinalEditorialDialogueWords(plan);

        org.junit.jupiter.api.Assertions.assertEquals(1, words.size());
        org.junit.jupiter.api.Assertions.assertEquals("the", words.getFirst().text());
        org.junit.jupiter.api.Assertions.assertEquals(42, words.getFirst().wordIndex());
        org.junit.jupiter.api.Assertions.assertEquals(10.25, words.getFirst().startTimeSeconds());
        org.junit.jupiter.api.Assertions.assertEquals(10.50, words.getFirst().endTimeSeconds());
        org.junit.jupiter.api.Assertions.assertTrue(words.getFirst().verified());
    }

    @org.junit.jupiter.api.Test
    void finalEditorialHandoffCarriesTrueIndexAndSupplementaryIdWithoutInventingIndexes() {
        var service = org.mockito.Mockito.mock(
                AnimeMomentHookPipelineService.class,
                org.mockito.Mockito.CALLS_REAL_METHODS
        );
        var raw = new com.yatharth.contentplatform.content.anime.moment.creative.finalplan
                .AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                1504, "I'm", "I'm", 1489.847, 1490.028,
                0.931, true, "P03 verified actor original word"
        );
        var supplementary = new com.yatharth.contentplatform.content.anime.moment.creative.finalplan
                .AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                null, "like", "like", 1417.664, 1417.966,
                0.666, true, "P03 original supplementary actor sidecar",
                "source119:original-dub-P03-sidecar:dessert:token04"
        );
        var speechScene = new com.yatharth.contentplatform.content.anime.moment.creative.finalplan
                .AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                0, "SOURCE_AUDIO", 1417.5, 1418.5, null,
                null, null, "NORMAL", "SQUARE_CINEMA", "dessert",
                false, false, java.util.List.of(supplementary)
        );
        var second = new com.yatharth.contentplatform.content.anime.moment.creative.finalplan
                .AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                1, "SOURCE_AUDIO", 1489.5, 1490.2, null,
                null, null, "NORMAL", "SQUARE_CINEMA", "reaction",
                false, false, java.util.List.of(raw)
        );
        var plan = new com.yatharth.contentplatform.content.anime.moment.creative.finalplan
                .AnimeMomentHookFinalEditorialPlanSubmission(
                "source", "context", "candidate", 30, 1417.5, 1490.2,
                "summary", "reason", java.util.List.of(speechScene, second)
        );
        var mapped = service.verifiedFinalEditorialDialogueWords(plan);
        org.junit.jupiter.api.Assertions.assertEquals(2, mapped.size());
        org.junit.jupiter.api.Assertions.assertNull(mapped.get(0).wordIndex());
        org.junit.jupiter.api.Assertions.assertEquals(
                supplementary.supplementaryTokenId(),
                mapped.get(0).supplementaryTokenId()
        );
        org.junit.jupiter.api.Assertions.assertEquals(1504, mapped.get(1).wordIndex());
        org.junit.jupiter.api.Assertions.assertNull(mapped.get(1).supplementaryTokenId());
        org.junit.jupiter.api.Assertions.assertEquals("like", mapped.get(0).text());
    }

    @org.junit.jupiter.api.Test
    void supplementalActorWordMustNotAcceptAnonymousOrForgedDualIdentity() {
        org.junit.jupiter.api.Assertions.assertThrows(
                IllegalArgumentException.class,
                () -> new SourceDialogueWord(
                        null, "dessert", 1419.14, 1419.866, 0.708,
                        true, null)
        );
        org.junit.jupiter.api.Assertions.assertThrows(
                IllegalArgumentException.class,
                () -> new SourceDialogueWord(
                        1387, "Granite", 1333.612, 1334.314, 0.555,
                        true, "forged:sidecar")
        );
        org.junit.jupiter.api.Assertions.assertThrows(
                IllegalArgumentException.class,
                () -> new SourceDialogueWord(
                        null, "dessert", 1419.14, 1419.866, 0.708,
                        false, "source119:unverified")
        );
    }

}
