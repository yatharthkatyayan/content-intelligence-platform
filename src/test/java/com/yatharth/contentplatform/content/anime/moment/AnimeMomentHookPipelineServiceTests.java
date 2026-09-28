package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.content.moment.CandidateMoment;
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

class AnimeMomentHookPipelineServiceTests {

    @Test
    void selectedCandidateFullWindowIsPropagatedRegardlessOfStrategyFocus() {
        AnimeMomentHookPipelineService service = new AnimeMomentHookPipelineService(
                null, null, null, null, null, null, null, null, null, null, null, null
        );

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


    private AnimeMomentHookPipelineService service() {
        return new AnimeMomentHookPipelineService(
                null, null, null, null, null, null, null, null, null, null, null, null
        );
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

}
