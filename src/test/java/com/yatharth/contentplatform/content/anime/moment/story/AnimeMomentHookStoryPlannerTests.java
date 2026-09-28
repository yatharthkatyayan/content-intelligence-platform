package com.yatharth.contentplatform.content.anime.moment.story;

import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class AnimeMomentHookStoryPlannerTests {

    private final AnimeMomentHookStoryPlanner planner =
            new AnimeMomentHookStoryPlanner(null, null);

    @Test
    void acceptsSparseAiAnchorsInsideExpandedStoryRange() {
        CandidateMoment candidate = candidate();
        AnimeMomentHookStoryPlan aiPlan = new AnimeMomentHookStoryPlan(
                101L,
                107L,
                "setup -> action -> reversal -> payoff",
                List.of(
                        beat(0, "SOURCE_ANCHOR", "SETUP", 101L, 102L),
                        beat(1, "SOURCE_ANCHOR", "ACTION", 104L, 105L),
                        beat(2, "SOURCE_ANCHOR", "PAYOFF", 107L, 107L)
                )
        );

        assertThatCode(() -> planner.validateAiPlan(aiPlan, episode(), candidate))
                .doesNotThrowAnyException();
    }

    @Test
    void derivesAllUncoveredRangesAsCompressibleGaps() {
        AnimeMomentHookStoryPlan aiPlan = new AnimeMomentHookStoryPlan(
                101L,
                107L,
                "setup -> action -> payoff",
                List.of(
                        beat(0, "SOURCE_ANCHOR", "SETUP", 102L, 102L),
                        beat(1, "SOURCE_ANCHOR", "ACTION", 104L, 105L),
                        beat(2, "SOURCE_ANCHOR", "PAYOFF", 107L, 107L)
                )
        );

        AnimeMomentHookStoryPlan normalized =
                planner.deriveCompressibleGaps(aiPlan, episode());

        assertThat(normalized.beats())
                .extracting(AnimeMomentHookStoryBeat::type)
                .containsExactly(
                        "COMPRESSIBLE_GAP",
                        "SOURCE_ANCHOR",
                        "COMPRESSIBLE_GAP",
                        "SOURCE_ANCHOR",
                        "COMPRESSIBLE_GAP",
                        "SOURCE_ANCHOR"
                );
        assertThat(normalized.beats().get(0).startSegmentId()).isEqualTo(101L);
        assertThat(normalized.beats().get(0).endSegmentId()).isEqualTo(101L);
        assertThat(normalized.beats().get(2).startSegmentId()).isEqualTo(103L);
        assertThat(normalized.beats().get(4).startSegmentId()).isEqualTo(106L);
    }

    @Test
    void rejectsAiGeneratedGapBecauseApplicationOwnsGapDerivation() {
        AnimeMomentHookStoryPlan aiPlan = new AnimeMomentHookStoryPlan(
                101L,
                107L,
                "bad",
                List.of(
                        beat(0, "SOURCE_ANCHOR", "SETUP", 101L, 102L),
                        beat(1, "COMPRESSIBLE_GAP", "CONNECTIVE", 103L, 103L),
                        beat(2, "SOURCE_ANCHOR", "PAYOFF", 104L, 107L)
                )
        );

        assertThatThrownBy(() -> planner.validateAiPlan(aiPlan, episode(), candidate()))
                .hasMessageContaining("SOURCE_ANCHOR beats only");
    }

    @Test
    void rejectsOverlappingAiAnchors() {
        AnimeMomentHookStoryPlan aiPlan = new AnimeMomentHookStoryPlan(
                101L,
                107L,
                "overlap",
                List.of(
                        beat(0, "SOURCE_ANCHOR", "SETUP", 101L, 104L),
                        beat(1, "SOURCE_ANCHOR", "ACTION", 104L, 107L)
                )
        );

        assertThatThrownBy(() -> planner.validateAiPlan(aiPlan, episode(), candidate()))
                .hasMessageContaining("cannot overlap");
    }

    private CandidateMoment candidate() {
        return new CandidateMoment(
                List.of(103L, 104L),
                "attack causes reversal",
                "hype",
                95
        );
    }

    private AnimeMomentHookStoryBeat beat(
            int order,
            String type,
            String role,
            long start,
            long end
    ) {
        return new AnimeMomentHookStoryBeat(
                order,
                type,
                role,
                start,
                end,
                "beat " + order,
                "editorial intent " + order
        );
    }

    private List<SourceSegment> episode() {
        return List.of(
                segment(101L, 0),
                segment(102L, 1),
                segment(103L, 2),
                segment(104L, 3),
                segment(105L, 4),
                segment(106L, 5),
                segment(107L, 6)
        );
    }

    private SourceSegment segment(long id, int index) {
        SourceSegment segment = new SourceSegment();
        segment.setId(id);
        segment.setSegmentIndex(index);
        segment.setStartTimeSeconds(index * 10);
        segment.setEndTimeSeconds(index * 10 + 8);
        segment.setText("segment " + id);
        return segment;
    }
}
