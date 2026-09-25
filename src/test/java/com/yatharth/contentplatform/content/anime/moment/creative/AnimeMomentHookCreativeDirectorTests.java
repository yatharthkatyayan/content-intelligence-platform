package com.yatharth.contentplatform.content.anime.moment.creative;

import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class AnimeMomentHookCreativeDirectorTests {

    private final AnimeMomentHookCreativeDirector director =
            new AnimeMomentHookCreativeDirector(null, null, new AnimeSourceWindowBuilder());

    private final AnimeMomentHookScript script = new AnimeMomentHookScript(
            "Kenpachi Breaks the Unbreakable",
            "Breaking Hoffnung should have ended the fight.",
            List.of(
                    "Instead, that attack gave Gerard exactly what he needed.",
                    "The Miracle turns damage into an even bigger problem."
            ),
            "Breaking the blade was only the beginning.",
            20
    );

    @Test
    void acceptsValidAnimePlanWithFinalEngagementClose() {
        CreativePlan converted = director.validateAndConvert(
                validPlan(),
                windows(),
                script
        );

        assertThat(converted.estimatedDurationSeconds()).isEqualTo(35);
        assertThat(converted.scenes()).hasSize(4);
        assertThat(converted.scenes().get(3).type()).isEqualTo("END");
        assertThat(converted.scenes().get(3).scriptTextRef())
                .isEqualTo("ENGAGEMENT_CLOSE");
    }

    @Test
    void rejectsNonPositiveAndOverMaximumDurations() {
        assertThatThrownBy(() -> director.validateAndConvert(
                new AnimeMomentHookCreativePlan(0, validScenes()),
                windows(),
                script
        )).hasMessageContaining("duration must be positive");

        assertThatThrownBy(() -> director.validateAndConvert(
                new AnimeMomentHookCreativePlan(176, validScenes()),
                windows(),
                script
        )).hasMessageContaining("exceeds 175 seconds");
    }

    @Test
    void rejectsDuplicateOrNonAscendingSceneOrders() {
        List<AnimeMomentHookCreativeScene> duplicate = List.of(
                play(0, List.of("W01"), 0.0, 5.0),
                play(0, List.of("W02"), 5.0, 10.0),
                play(2, List.of("W03"), 10.0, 15.0),
                end(3, "ENGAGEMENT_CLOSE")
        );

        assertThatThrownBy(() -> director.validateAndConvert(
                new AnimeMomentHookCreativePlan(35, duplicate), windows(), script
        )).hasMessageContaining("Duplicate anime creative scene order");

        List<AnimeMomentHookCreativeScene> descending = List.of(
                play(1, List.of("W01"), 0.0, 5.0),
                play(0, List.of("W02"), 5.0, 10.0),
                play(2, List.of("W03"), 10.0, 15.0),
                end(3, "ENGAGEMENT_CLOSE")
        );

        assertThatThrownBy(() -> director.validateAndConvert(
                new AnimeMomentHookCreativePlan(35, descending), windows(), script
        )).hasMessageContaining("strictly ascending");
    }

    @Test
    void requiresExactlyOneFinalEndUsingEngagementClose() {
        List<AnimeMomentHookCreativeScene> endNotFinal = List.of(
                play(0, List.of("W01"), 0.0, 5.0),
                play(1, List.of("W02"), 5.0, 10.0),
                end(2, "ENGAGEMENT_CLOSE"),
                play(3, List.of("W03"), 10.0, 15.0)
        );

        assertThatThrownBy(() -> director.validateAndConvert(
                new AnimeMomentHookCreativePlan(35, endNotFinal), windows(), script
        )).hasMessageContaining("END must be the final");

        List<AnimeMomentHookCreativeScene> wrongRef = List.of(
                play(0, List.of("W01"), 0.0, 5.0),
                play(1, List.of("W02"), 5.0, 10.0),
                play(2, List.of("W03"), 10.0, 15.0),
                end(3, "HOOK")
        );

        assertThatThrownBy(() -> director.validateAndConvert(
                new AnimeMomentHookCreativePlan(35, wrongRef), windows(), script
        )).hasMessageContaining("END must reference ENGAGEMENT_CLOSE");

        List<AnimeMomentHookCreativeScene> noEnd = List.of(
                play(0, List.of("W01"), 0.0, 5.0),
                play(1, List.of("W02"), 5.0, 10.0),
                play(2, List.of("W03"), 10.0, 15.0)
        );

        assertThatThrownBy(() -> director.validateAndConvert(
                new AnimeMomentHookCreativePlan(30, noEnd), windows(), script
        )).hasMessageContaining("exactly one END");
    }

    @Test
    void narrationOverSourceMustUsePositiveVisualGapRangeAndCannotMuteDialogue() {
        List<AnimeMomentHookCreativeScene> invalidRange = List.of(
                play(0, List.of("W01"), 0.0, 5.0),
                narrationOverSource(1, List.of("W02"), 7.0, 7.0),
                play(2, List.of("W02"), 5.0, 10.0),
                play(3, List.of("W03"), 10.0, 15.0),
                end(4, "ENGAGEMENT_CLOSE")
        );

        assertThatThrownBy(() -> director.validateAndConvert(
                new AnimeMomentHookCreativePlan(35, invalidRange), windows(), script
        )).hasMessageContaining("valid source range");

        List<AnimeMomentHookCreativeScene> mutesDialogue = List.of(
                narrationOverSource(0, List.of("W01"), 0.0, 5.0),
                play(1, List.of("W01"), 0.0, 5.0),
                play(2, List.of("W02"), 5.0, 10.0),
                play(3, List.of("W03"), 10.0, 15.0),
                end(4, "ENGAGEMENT_CLOSE")
        );

        assertThatThrownBy(() -> director.validateAndConvert(
                new AnimeMomentHookCreativePlan(35, mutesDialogue), windows(), script
        )).hasMessageContaining("cannot mute a DIALOGUE_RUN");
    }

    @Test
    void convertsNarrationOverSourceToStaticNarrationWhenMovingWindowIsTooShort() {
        List<AnimeMomentHookCreativeScene> scenes = List.of(
                play(0, List.of("W01"), 0.0, 5.0),
                new AnimeMomentHookCreativeScene(
                        1, "NARRATION_OVER_SOURCE", 2,
                        List.of("W02"), "NARRATION_0",
                        null, null, 5.0, 7.0
                ),
                play(2, List.of("W02"), 7.0, 10.0),
                play(3, List.of("W03"), 10.0, 15.0),
                end(4, "ENGAGEMENT_CLOSE")
        );

        CreativePlan converted = director.validateAndConvert(
                new AnimeMomentHookCreativePlan(35, scenes), windows(), script
        );

        assertThat(converted.scenes().get(1).type()).isEqualTo("NARRATION");
        assertThat(converted.scenes().get(1).durationSeconds())
                .isGreaterThanOrEqualTo(
                        director.minimumPlannedNarrationSeconds(
                                script.narrationBlocks().get(0)
                        )
                );
    }

    @Test
    void preservesNarrationOverSourceWhenShortVisualGapIsLongEnough() {
        List<AnimeSourceWindow> shortGapWindows = List.of(
                new AnimeSourceWindow("W01", "DIALOGUE_RUN", 0, 5,
                        List.of(1L), "setup dialogue", null, null),
                new AnimeSourceWindow("W02", "VISUAL_GAP", 5, 12,
                        List.of(), "NO SUBTITLES", "setup dialogue", "reaction dialogue"),
                new AnimeSourceWindow("W03", "DIALOGUE_RUN", 12, 17,
                        List.of(2L), "reaction dialogue", null, null),
                new AnimeSourceWindow("W04", "VISUAL_GAP", 17, 20,
                        List.of(), "NO SUBTITLES", "reaction dialogue", "consequence"),
                new AnimeSourceWindow("W05", "DIALOGUE_RUN", 20, 25,
                        List.of(3L), "consequence", null, null)
        );

        List<AnimeMomentHookCreativeScene> scenes = List.of(
                play(0, List.of("W01"), 0.0, 5.0),
                new AnimeMomentHookCreativeScene(
                        1, "NARRATION_OVER_SOURCE", 7,
                        List.of("W02"), "NARRATION_0",
                        null, null, 5.0, 12.0
                ),
                play(2, List.of("W03"), 12.0, 17.0),
                play(3, List.of("W04"), 17.0, 20.0),
                play(4, List.of("W05"), 20.0, 25.0),
                end(5, "ENGAGEMENT_CLOSE")
        );

        CreativePlan converted = director.validateAndConvert(
                new AnimeMomentHookCreativePlan(45, scenes), shortGapWindows, script
        );

        assertThat(converted.scenes())
                .anyMatch(scene -> "NARRATION_OVER_SOURCE".equals(scene.type())
                        && "NARRATION_0".equals(scene.scriptTextRef()));
    }

    @Test
    void convertsNarrationOverLongVisualGapToStaticNarrationAndRestoresSourceAudio() {
        List<AnimeSourceWindow> longGapWindows = List.of(
                new AnimeSourceWindow("W01", "DIALOGUE_RUN", 0, 5,
                        List.of(1L), "setup dialogue", null, null),
                new AnimeSourceWindow("W02", "VISUAL_GAP", 5, 20,
                        List.of(), "NO SUBTITLES", "setup dialogue", "reaction dialogue"),
                new AnimeSourceWindow("W03", "DIALOGUE_RUN", 20, 25,
                        List.of(2L), "reaction dialogue", null, null)
        );

        List<AnimeMomentHookCreativeScene> scenes = List.of(
                play(0, List.of("W01"), 0.0, 5.0),
                new AnimeMomentHookCreativeScene(
                        1, "NARRATION_OVER_SOURCE", 8,
                        List.of("W02"), "NARRATION_0",
                        null, null, 5.0, 13.0
                ),
                play(2, List.of("W02"), 13.0, 20.0),
                play(3, List.of("W03"), 20.0, 25.0),
                end(4, "ENGAGEMENT_CLOSE")
        );

        CreativePlan converted = director.validateAndConvert(
                new AnimeMomentHookCreativePlan(45, scenes), longGapWindows, script
        );

        assertThat(converted.scenes())
                .anyMatch(scene -> "NARRATION".equals(scene.type())
                        && "NARRATION_0".equals(scene.scriptTextRef())
                        && Double.valueOf(5.0).equals(scene.freezeTimeSeconds()));

        assertThat(converted.scenes())
                .anyMatch(scene -> "PLAY_SOURCE".equals(scene.type())
                        && scene.sourceStartTimeSeconds() != null
                        && scene.sourceEndTimeSeconds() != null
                        && scene.sourceStartTimeSeconds() <= 5.0
                        && scene.sourceEndTimeSeconds() >= 13.0);
    }

    @Test
    void narrationFitEstimatorCatchesTheTwoSecondZarakiCase() {
        int minimumSeconds = director.minimumPlannedNarrationSeconds(
                "After generations of speculation, Kenpachi stops hiding behind a "
                        + "constant-release myth and calls upon his true blade."
        );

        assertThat(minimumSeconds).isGreaterThan(2);
    }

    @Test
    void fillsUncoveredCandidateIntervalsWithPlaySource() {
        List<AnimeSourceWindow> windows = List.of(
                new AnimeSourceWindow("W01", "DIALOGUE_RUN", 0, 5,
                        List.of(1L), "setup", null, null),
                new AnimeSourceWindow("W02", "VISUAL_GAP", 5, 10,
                        List.of(), "NO SUBTITLES", "setup", "reaction"),
                new AnimeSourceWindow("W03", "DIALOGUE_RUN", 10, 15,
                        List.of(2L), "reaction", null, null)
        );

        List<AnimeMomentHookCreativeScene> scenes = List.of(
                play(0, List.of("W01"), 0, 5),
                // Deliberately omit 5-8. The plan still plays part of the visual
                // gap so coverage validation passes, then Java restores 5-8.
                play(1, List.of("W02"), 8, 10),
                play(2, List.of("W03"), 10, 15),
                end(3, "ENGAGEMENT_CLOSE")
        );

        CreativePlan converted = director.validateAndConvert(
                new AnimeMomentHookCreativePlan(35, scenes), windows, script
        );

        assertThat(converted.scenes())
                .anyMatch(scene -> "PLAY_SOURCE".equals(scene.type())
                        && Double.valueOf(5.0).equals(scene.sourceStartTimeSeconds())
                        && Double.valueOf(8.0).equals(scene.sourceEndTimeSeconds()));
    }

    private AnimeMomentHookCreativePlan validPlan() {
        return new AnimeMomentHookCreativePlan(35, validScenes());
    }

    private List<AnimeMomentHookCreativeScene> validScenes() {
        return List.of(
                play(0, List.of("W01"), 0.0, 5.0),
                play(1, List.of("W02"), 5.0, 10.0),
                play(2, List.of("W03"), 10.0, 15.0),
                end(3, "ENGAGEMENT_CLOSE")
        );
    }

    private List<AnimeSourceWindow> windows() {
        return List.of(
                new AnimeSourceWindow("W01", "DIALOGUE_RUN", 0, 5,
                        List.of(1L), "setup dialogue", null, null),
                new AnimeSourceWindow("W02", "VISUAL_GAP", 5, 10,
                        List.of(), "NO SUBTITLES", "setup dialogue", "reaction dialogue"),
                new AnimeSourceWindow("W03", "DIALOGUE_RUN", 10, 15,
                        List.of(2L), "reaction dialogue", null, null)
        );
    }

    private AnimeMomentHookCreativeScene play(
            int order,
            List<String> windows,
            double start,
            double end
    ) {
        return new AnimeMomentHookCreativeScene(
                order, "PLAY_SOURCE", Math.max(1, (int) Math.ceil(end - start)),
                windows, "NONE", null, null, start, end
        );
    }

    private AnimeMomentHookCreativeScene narrationOverSource(
            int order,
            List<String> windows,
            double start,
            double end
    ) {
        return new AnimeMomentHookCreativeScene(
                order, "NARRATION_OVER_SOURCE", 5,
                windows, "NARRATION_0", null, null, start, end
        );
    }

    private AnimeMomentHookCreativeScene end(int order, String ref) {
        return new AnimeMomentHookCreativeScene(
                order, "END", 4, List.of(), ref,
                null, null, null, null
        );
    }
}
