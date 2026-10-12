package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

class AnimeMomentHookFinalEditorialPlanMaterializerTests {

    private final AnimeMomentHookFinalEditorialPlanMaterializer materializer =
            new AnimeMomentHookFinalEditorialPlanMaterializer();

    @Test
    void materializesPersistedFinalPlanWithoutAnyAiDecision() {
        AnimeMomentHookFinalEditorialPlanSubmission submission =
                new AnimeMomentHookFinalEditorialPlanSubmission(
                        "source",
                        "context",
                        "candidate-1",
                        30,
                        0.0,
                        30.0,
                        "setup through payoff",
                        "Earlier plan lacked context",
                        List.of(
                                new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                                        0,
                                        "SOURCE_AUDIO",
                                        0.0,
                                        5.0,
                                        null,
                                        null,
                                        null,
                                        "NORMAL",
                                        "FIT_BLUR",
                                        "Preserve setup"
                                ),
                                new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                                        1,
                                        "NARRATION_OVER_SOURCE",
                                        5.0,
                                        10.0,
                                        7.5,
                                        5,
                                        "Bridge the two threats.",
                                        "NORMAL",
                                        "PORTRAIT_CENTER",
                                        "Compress connective material",
                                        false,
                                        false,
                                        List.of(),
                                        null,
                                        null,
                                        "PREMIUM_SDR_LIGHT"
                                ),
                                new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                                        2,
                                        "SOURCE_AUDIO",
                                        10.0,
                                        15.0,
                                        null,
                                        null,
                                        null,
                                        "NORMAL",
                                        "FIT_BLUR",
                                        "Preserve payoff"
                                )
                        )
                );

        AnimeMomentHookFinalEditorialPlanResponse response =
                new AnimeMomentHookFinalEditorialPlanResponse(
                        86L,
                        "source",
                        "context",
                        "candidate-1",
                        "anime-moment-hook-editorial-v1",
                        "anime-moment-hook-editorial-script-v1",
                        AnimeMomentHookFinalEditorialPlanService.FINAL_PLAN_VERSION,
                        "gpt-5.6-sol",
                        "candidate-hash",
                        "script-hash",
                        30,
                        0.0,
                        30.0,
                        submission,
                        Instant.now(),
                        Instant.now()
                );

        var result = materializer.materialize(
                response,
                List.of(
                        segment(1L, 0, 5),
                        segment(2L, 5, 10),
                        segment(3L, 10, 15),
                        segment(4L, 15, 20)
                )
        );

        assertThat(result.creativePlan().scenes())
                .extracting(scene -> scene.type())
                .containsExactly(
                        "PLAY_SOURCE",
                        "NARRATION_OVER_SOURCE",
                        "PLAY_SOURCE"
                );
        assertThat(result.creativePlan().estimatedDurationSeconds()).isEqualTo(15);
        assertThat(result.script().narrationBlocks())
                .containsExactly("Bridge the two threats.");
        assertThat(result.storyPlan().narrativeStartSegmentId()).isEqualTo(1L);
        assertThat(result.storyPlan().narrativeEndSegmentId()).isEqualTo(4L);
        assertThat(result.creativePlan().scenes().get(1).sourceStartTimeSeconds())
                .isEqualTo(5.0);
        assertThat(result.creativePlan().scenes().get(1).sourceEndTimeSeconds())
                .isEqualTo(10.0);
        assertThat(result.creativePlan().scenes().get(1).visual().pictureGrade())
                .isEqualTo("PREMIUM_SDR_LIGHT");
        assertThat(result.creativePlan().scenes().get(0).visual().pictureGrade())
                .isNull(); // Backward-compatible old final plan.

    }

    private SourceSegment segment(long id, int start, int end) {
        SourceSegment segment = new SourceSegment();
        segment.setId(id);
        segment.setStartTimeSeconds(start);
        segment.setEndTimeSeconds(end);
        segment.setText("segment-" + id);
        return segment;
    }
}
