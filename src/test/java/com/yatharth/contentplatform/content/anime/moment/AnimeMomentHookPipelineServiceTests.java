package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class AnimeMomentHookPipelineServiceTests {

    @Test
    void selectedCandidateFullWindowIsPropagatedRegardlessOfStrategyFocus() {
        AnimeMomentHookPipelineService service = new AnimeMomentHookPipelineService(
                null, null, null, null, null, null, null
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
                        scene(1, "PLAY_SOURCE", 80, 100.0, 180.0)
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
                "exceeds 175 seconds after normalization"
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
                null, null, null, null, null, null, null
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
}
