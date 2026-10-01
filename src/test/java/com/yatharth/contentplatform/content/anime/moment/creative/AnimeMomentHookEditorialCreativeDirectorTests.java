package com.yatharth.contentplatform.content.anime.moment.creative;

import com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeSelectionPlan;
import com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeTimeline;
import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.moment.creative.CreativeFramingMode;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class AnimeMomentHookEditorialCreativeDirectorTests {

    private final AnimeMomentHookCreativeDirector director =
            new AnimeMomentHookCreativeDirector(
                    null,
                    null,
                    new AnimeSourceWindowBuilder()
            );

    @Test
    void convertsConstrainedSelectionsWithoutChangingAuthoritativeOrder() {
        AnimeMomentHookEditorialCreativeTimeline timeline = timeline();
        AnimeMomentHookScript script = script();

        AnimeMomentHookEditorialCreativeSelectionPlan selection =
                new AnimeMomentHookEditorialCreativeSelectionPlan(
                        List.of(
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        0, 1.0, 4.0, null, "FIT_BLUR", "keep the complete setup line"
                                ),
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        1, 5.0, 10.0, null, "PORTRAIT_CENTER", "use moving reaction footage"
                                ),
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        2, null, null, 10.0, "PORTRAIT_CENTER", "freeze at the payoff boundary"
                                ),
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        3, 10.0, 14.0, null, "COVER_CROP", "preserve payoff source audio"
                                )
                        )
                );

        CreativePlan plan = director.validateEditorialSelectionAndConvert(
                selection,
                timeline,
                script,
                segments()
        );

        assertThat(plan.scenes())
                .extracting(scene -> scene.type())
                .containsExactly(
                        "PLAY_SOURCE",
                        "NARRATION_OVER_SOURCE",
                        "NARRATION",
                        "PLAY_SOURCE"
                );

        assertThat(plan.scenes().get(0).sourceStartTimeSeconds()).isEqualTo(1.0);
        assertThat(plan.scenes().get(0).sourceEndTimeSeconds()).isEqualTo(4.0);
        assertThat(plan.scenes().get(0).visual().framing())
                .isEqualTo(CreativeFramingMode.FIT_BLUR);

        assertThat(plan.scenes().get(1).scriptTextRef()).isEqualTo("NARRATION_0");
        assertThat(plan.scenes().get(1).voiceoverText()).isEqualTo("Bridge narration");

        assertThat(plan.scenes().get(2).freezeTimeSeconds()).isEqualTo(10.0);
        assertThat(plan.scenes().get(2).scriptTextRef()).isEqualTo("NARRATION_1");

        assertThat(plan.scenes().get(3).scriptTextRef()).isEqualTo("NONE");
    }

    @Test
    void rejectsSourceAudioSelectionOutsideAuthoritativeRegion() {
        AnimeMomentHookEditorialCreativeSelectionPlan selection =
                new AnimeMomentHookEditorialCreativeSelectionPlan(
                        List.of(
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        0, -1.0, 4.0, null, "FIT_BLUR", "invalid"
                                ),
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        1, 5.0, 10.0, null, "PORTRAIT_CENTER", "valid"
                                ),
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        2, null, null, 10.0, "PORTRAIT_CENTER", "valid"
                                ),
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        3, 10.0, 14.0, null, "FIT_BLUR", "valid"
                                )
                        )
                );

        assertThatThrownBy(() -> director.validateEditorialSelectionAndConvert(
                selection,
                timeline(),
                script(),
                segments()
        )).isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("escapes authoritative GPT region");
    }

    @Test
    void rejectsMovingNarrationThatIsLongerThanNeeded() {
        AnimeMomentHookEditorialCreativeTimeline longWindowTimeline =
                new AnimeMomentHookEditorialCreativeTimeline(
                        0,
                        "candidate-1",
                        "source",
                        "context",
                        "anime-moment-hook-editorial-v1",
                        "anime-moment-hook-editorial-script-v1",
                        "gpt-5.6-sol",
                        30,
                        0.0,
                        15.0,
                        List.of(
                                unit(0, "SOURCE_AUDIO_REGION", 0.0, 5.0, null, false, null, "setup"),
                                unit(1, "NARRATION_REGION", 5.0, 12.0, 3, true, "Bridge narration", null),
                                unit(2, "NARRATION_REGION", 12.0, 12.0, 3, false, "Static narration", null),
                                unit(3, "SOURCE_AUDIO_REGION", 12.0, 15.0, null, false, null, "payoff")
                        )
                );

        AnimeMomentHookEditorialCreativeSelectionPlan selection =
                new AnimeMomentHookEditorialCreativeSelectionPlan(
                        List.of(
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        0, 1.0, 4.0, null, "FIT_BLUR", "valid"
                                ),
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        1, 5.0, 11.0, null, "FIT_BLUR", "too long for 3 second narration"
                                ),
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        2, null, null, 12.0, "PORTRAIT_CENTER", "valid"
                                ),
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        3, 12.0, 14.0, null, "FIT_BLUR", "valid"
                                )
                        )
                );

        assertThatThrownBy(() -> director.validateEditorialSelectionAndConvert(
                selection,
                longWindowTimeline,
                script(),
                segments()
        )).isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("unnecessarily long");
    }

    @Test
    void usesAuthoritativeTimelineNarrationDurationWithoutLegacySafetyRecalculation() {
        AnimeMomentHookEditorialCreativeTimeline authoritativeTimeline =
                new AnimeMomentHookEditorialCreativeTimeline(
                        0,
                        "candidate-1",
                        "source",
                        "context",
                        "anime-moment-hook-editorial-v1",
                        "anime-moment-hook-editorial-script-v1",
                        "gpt-5.6-sol",
                        30,
                        0.0,
                        20.0,
                        List.of(
                                unit(0, "SOURCE_AUDIO_REGION", 0.0, 5.0, null, false, null, "setup"),
                                unit(1, "NARRATION_REGION", 5.0, 16.0, 11, true,
                                        "One two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty twenty-one twenty-two twenty-three twenty-four twenty-five twenty-six twenty-seven",
                                        null),
                                unit(2, "SOURCE_AUDIO_REGION", 16.0, 20.0, null, false, null, "payoff")
                        )
                );

        AnimeMomentHookEditorialCreativeSelectionPlan selection =
                new AnimeMomentHookEditorialCreativeSelectionPlan(
                        List.of(
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        0, 1.0, 4.0, 2.0, "FIT_BLUR", "valid"
                                ),
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        1, 5.0, 16.0, 10.0, "FIT_BLUR",
                                        "exactly matches authoritative 11 second narration duration"
                                ),
                                new AnimeMomentHookEditorialCreativeSelectionPlan.UnitSelection(
                                        2, 16.0, 19.0, 17.0, "FIT_BLUR", "valid"
                                )
                        )
                );

        CreativePlan plan = director.validateEditorialSelectionAndConvert(
                selection,
                authoritativeTimeline,
                new AnimeMomentHookScript(
                        "Title",
                        "",
                        List.of(authoritativeTimeline.units().get(1).narrationText()),
                        "",
                        11
                ),
                List.of(
                        segment(1L, 0, 5),
                        segment(2L, 5, 16),
                        segment(3L, 16, 20)
                )
        );

        assertThat(plan.scenes()).hasSize(3);
        assertThat(plan.scenes().get(1).durationSeconds()).isEqualTo(11);
        assertThat(plan.scenes().get(1).sourceStartTimeSeconds()).isEqualTo(5.0);
        assertThat(plan.scenes().get(1).sourceEndTimeSeconds()).isEqualTo(16.0);
    }

    private AnimeMomentHookEditorialCreativeTimeline timeline() {
        return new AnimeMomentHookEditorialCreativeTimeline(
                0,
                "candidate-1",
                "source",
                "context",
                "anime-moment-hook-editorial-v1",
                "anime-moment-hook-editorial-script-v1",
                "gpt-5.6-sol",
                30,
                0.0,
                15.0,
                List.of(
                        unit(0, "SOURCE_AUDIO_REGION", 0.0, 5.0, null, false, null, "setup"),
                        unit(1, "NARRATION_REGION", 5.0, 10.0, 3, true, "Bridge narration", null),
                        unit(2, "NARRATION_REGION", 10.0, 10.0, 3, false, "Static narration", null),
                        unit(3, "SOURCE_AUDIO_REGION", 10.0, 15.0, null, false, null, "payoff")
                )
        );
    }

    private AnimeMomentHookEditorialCreativeTimeline.Unit unit(
            int order,
            String type,
            double start,
            double end,
            Integer narrationSeconds,
            boolean movingFits,
            String narrationText,
            String anchorKey
    ) {
        return new AnimeMomentHookEditorialCreativeTimeline.Unit(
                order,
                type,
                "SOURCE_AUDIO_REGION".equals(type) ? "PLAY_SOURCE" : "NARRATION_OVER_SOURCE",
                "SOURCE_AUDIO_REGION".equals(type) ? null : "NARRATION",
                anchorKey,
                null,
                null,
                start,
                end,
                end - start,
                end > start,
                narrationSeconds,
                movingFits,
                List.of(1L, 2L, 3L),
                "TEST",
                "TEST",
                narrationText,
                "purpose-" + order,
                "SOURCE_AUDIO_REGION".equals(type) ? "SETUP" : null,
                "SOURCE_AUDIO_REGION".equals(type) ? "REQUIRED" : null,
                "SOURCE_AUDIO_REGION".equals(type),
                "SOURCE_AUDIO_REGION".equals(type)
        );
    }

    private AnimeMomentHookScript script() {
        return new AnimeMomentHookScript(
                "Title",
                "",
                List.of("Bridge narration", "Static narration"),
                "",
                6
        );
    }

    private List<SourceSegment> segments() {
        return List.of(
                segment(1L, 0, 5),
                segment(2L, 5, 10),
                segment(3L, 10, 15)
        );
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
