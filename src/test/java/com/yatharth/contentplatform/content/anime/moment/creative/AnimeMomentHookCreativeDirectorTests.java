package com.yatharth.contentplatform.content.anime.moment.creative;

import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryBeat;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeFramingMode;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class AnimeMomentHookCreativeDirectorTests {

    private final AnimeMomentHookCreativeDirector director =
            new AnimeMomentHookCreativeDirector(
                    null,
                    null,
                    new AnimeSourceWindowBuilder()
            );

    private final AnimeMomentHookScript script =
            new AnimeMomentHookScript(
                    "Moment Hook Test",
                    "Something impossible just happened.",
                    List.of(
                            "The moment changes the entire fight.",
                            "What looked like an ending becomes a bigger problem."
                    ),
                    "And that was only the beginning.",
                    20
            );

    @Test
    void acceptsValidAnimePlanWithFinalEngagementClose() {
        CreativePlan converted =
                director.validateAndConvert(
                        validPlan(),
                        windows(),
                        script
                );

        assertThat(
                converted.estimatedDurationSeconds()
        ).isEqualTo(35);

        assertThat(
                converted.scenes()
        ).hasSize(4);

        assertThat(
                converted.scenes()
                        .get(3)
                        .type()
        ).isEqualTo("END");

        assertThat(
                converted.scenes()
                        .get(3)
                        .scriptTextRef()
        ).isEqualTo("ENGAGEMENT_CLOSE");
    }

    @Test
    void rejectsNarrationOverProtectedSourceAnchor() {
        AnimeMomentHookStoryPlan storyPlan = new AnimeMomentHookStoryPlan(
                1L,
                2L,
                "setup -> payoff",
                List.of(
                        new AnimeMomentHookStoryBeat(
                                0,
                                "SOURCE_ANCHOR",
                                "SETUP",
                                1L,
                                1L,
                                "important setup",
                                "preserve original audio"
                        ),
                        new AnimeMomentHookStoryBeat(
                                1,
                                "COMPRESSIBLE_GAP",
                                "CONNECTIVE",
                                2L,
                                2L,
                                "bridge",
                                "compress if useful"
                        )
                )
        );

        AnimeMomentHookCreativePlan plan = new AnimeMomentHookCreativePlan(
                20,
                List.of(
                        narrationOverSource(
                                0,
                                List.of("W01"),
                                0.0,
                                5.0,
                                "HOOK"
                        ),
                        play(
                                1,
                                List.of("W03"),
                                10.0,
                                15.0
                        ),
                        end(2, "ENGAGEMENT_CLOSE")
                )
        );

        assertThatThrownBy(() -> director.validateAndConvert(
                plan,
                windows(),
                script,
                storyPlan
        )).hasMessageContaining(
                "cannot overlap protected SOURCE_ANCHOR footage"
        );
    }

    @Test
    void rejectsPlanThatCutsOffProtectedSourceAnchor() {
        AnimeMomentHookStoryPlan storyPlan = new AnimeMomentHookStoryPlan(
                1L,
                2L,
                "setup -> payoff",
                List.of(
                        new AnimeMomentHookStoryBeat(
                                0,
                                "SOURCE_ANCHOR",
                                "SETUP",
                                1L,
                                1L,
                                "important setup",
                                "preserve original audio"
                        ),
                        new AnimeMomentHookStoryBeat(
                                1,
                                "COMPRESSIBLE_GAP",
                                "CONNECTIVE",
                                2L,
                                2L,
                                "bridge",
                                "compress if useful"
                        )
                )
        );

        AnimeMomentHookCreativePlan plan = new AnimeMomentHookCreativePlan(
                20,
                List.of(
                        play(
                                0,
                                List.of("W01"),
                                2.0,
                                5.0
                        ),
                        play(
                                1,
                                List.of("W03"),
                                10.0,
                                15.0
                        ),
                        end(2, "ENGAGEMENT_CLOSE")
                )
        );

        assertThatThrownBy(() -> director.validateAndConvert(
                plan,
                windows(),
                script,
                storyPlan
        )).hasMessageContaining(
                "fully preserved with PLAY_SOURCE"
        );
    }

    @Test
    void allowsStaticNarrationOpening() {
        List<AnimeMomentHookCreativeScene> scenes =
                List.of(
                        narration(
                                0,
                                List.of("W01"),
                                0.0,
                                "HOOK"
                        ),
                        play(
                                1,
                                List.of("W01"),
                                0.0,
                                5.0
                        ),
                        play(
                                2,
                                List.of("W02"),
                                5.0,
                                10.0
                        ),
                        end(
                                3,
                                "ENGAGEMENT_CLOSE"
                        )
                );

        CreativePlan converted =
                director.validateAndConvert(
                        new AnimeMomentHookCreativePlan(
                                30,
                                scenes
                        ),
                        windows(),
                        script
                );

        assertThat(
                converted.scenes()
                        .get(0)
                        .type()
        ).isEqualTo("NARRATION");

        assertThat(
                converted.scenes()
                        .get(0)
                        .scriptTextRef()
        ).isEqualTo("HOOK");
    }

    @Test
    void allowsNarrationOverDialogueWhenAiChoosesIt() {
        List<AnimeMomentHookCreativeScene> scenes =
                List.of(
                        narrationOverSource(
                                0,
                                List.of("W01"),
                                0.0,
                                5.0,
                                "HOOK"
                        ),
                        play(
                                1,
                                List.of("W02"),
                                5.0,
                                10.0
                        ),
                        play(
                                2,
                                List.of("W03"),
                                10.0,
                                15.0
                        ),
                        end(
                                3,
                                "ENGAGEMENT_CLOSE"
                        )
                );

        CreativePlan converted =
                director.validateAndConvert(
                        new AnimeMomentHookCreativePlan(
                                35,
                                scenes
                        ),
                        windows(),
                        script
                );

        assertThat(
                converted.scenes()
                        .get(0)
                        .type()
        ).isEqualTo("NARRATION_OVER_SOURCE");

        assertThat(
                converted.scenes()
                        .get(0)
                        .scriptTextRef()
        ).isEqualTo("HOOK");
    }

    @Test
    void forcesPortraitCenterAsBaseFallbackForCurrentPass() {
        AnimeMomentHookCreativeScene fitBlurScene =
                new AnimeMomentHookCreativeScene(
                        0,
                        "PLAY_SOURCE",
                        5,
                        List.of("W01"),
                        "NONE",
                        null,
                        null,
                        0.0,
                        5.0,
                        "FIT_BLUR"
                );

        CreativePlan converted =
                director.validateAndConvert(
                        new AnimeMomentHookCreativePlan(
                                35,
                                List.of(
                                        fitBlurScene,
                                        play(
                                                1,
                                                List.of("W02"),
                                                5.0,
                                                10.0
                                        ),
                                        play(
                                                2,
                                                List.of("W03"),
                                                10.0,
                                                15.0
                                        ),
                                        end(
                                                3,
                                                "ENGAGEMENT_CLOSE"
                                        )
                                )
                        ),
                        windows(),
                        script
                );

        assertThat(
                converted.scenes()
                        .get(0)
                        .visual()
                        .framing()
        ).isEqualTo(
                CreativeFramingMode.PORTRAIT_CENTER
        );
    }

    @Test
    void rejectsNonPositiveAndOverMaximumDurations() {
        assertThatThrownBy(
                () ->
                        director.validateAndConvert(
                                new AnimeMomentHookCreativePlan(
                                        0,
                                        validScenes()
                                ),
                                windows(),
                                script
                        )
        ).hasMessageContaining(
                "duration must be positive"
        );

        assertThatThrownBy(
                () ->
                        director.validateAndConvert(
                                new AnimeMomentHookCreativePlan(
                                        181,
                                        validScenes()
                                ),
                                windows(),
                                script
                        )
        ).hasMessageContaining(
                "exceeds 180 seconds"
        );
    }

    @Test
    void rejectsDuplicateOrNonAscendingSceneOrders() {
        List<AnimeMomentHookCreativeScene> duplicate =
                List.of(
                        play(
                                0,
                                List.of("W01"),
                                0.0,
                                5.0
                        ),
                        play(
                                0,
                                List.of("W02"),
                                5.0,
                                10.0
                        ),
                        play(
                                2,
                                List.of("W03"),
                                10.0,
                                15.0
                        ),
                        end(
                                3,
                                "ENGAGEMENT_CLOSE"
                        )
                );

        assertThatThrownBy(
                () ->
                        director.validateAndConvert(
                                new AnimeMomentHookCreativePlan(
                                        35,
                                        duplicate
                                ),
                                windows(),
                                script
                        )
        ).hasMessageContaining(
                "Duplicate anime creative scene order"
        );

        List<AnimeMomentHookCreativeScene> descending =
                List.of(
                        play(
                                1,
                                List.of("W01"),
                                0.0,
                                5.0
                        ),
                        play(
                                0,
                                List.of("W02"),
                                5.0,
                                10.0
                        ),
                        play(
                                2,
                                List.of("W03"),
                                10.0,
                                15.0
                        ),
                        end(
                                3,
                                "ENGAGEMENT_CLOSE"
                        )
                );

        assertThatThrownBy(
                () ->
                        director.validateAndConvert(
                                new AnimeMomentHookCreativePlan(
                                        35,
                                        descending
                                ),
                                windows(),
                                script
                        )
        ).hasMessageContaining(
                "strictly ascending"
        );
    }

    @Test
    void requiresExactlyOneFinalEndUsingEngagementClose() {
        List<AnimeMomentHookCreativeScene> endNotFinal =
                List.of(
                        play(
                                0,
                                List.of("W01"),
                                0.0,
                                5.0
                        ),
                        end(
                                1,
                                "ENGAGEMENT_CLOSE"
                        ),
                        play(
                                2,
                                List.of("W02"),
                                5.0,
                                10.0
                        )
                );

        assertThatThrownBy(
                () ->
                        director.validateAndConvert(
                                new AnimeMomentHookCreativePlan(
                                        35,
                                        endNotFinal
                                ),
                                windows(),
                                script
                        )
        ).hasMessageContaining(
                "END must be the final"
        );

        List<AnimeMomentHookCreativeScene> wrongRef =
                List.of(
                        play(
                                0,
                                List.of("W01"),
                                0.0,
                                5.0
                        ),
                        play(
                                1,
                                List.of("W02"),
                                5.0,
                                10.0
                        ),
                        end(
                                2,
                                "HOOK"
                        )
                );

        assertThatThrownBy(
                () ->
                        director.validateAndConvert(
                                new AnimeMomentHookCreativePlan(
                                        35,
                                        wrongRef
                                ),
                                windows(),
                                script
                        )
        ).hasMessageContaining(
                "END must reference ENGAGEMENT_CLOSE"
        );

        List<AnimeMomentHookCreativeScene> noEnd =
                List.of(
                        play(
                                0,
                                List.of("W01"),
                                0.0,
                                5.0
                        ),
                        play(
                                1,
                                List.of("W02"),
                                5.0,
                                10.0
                        )
                );

        assertThatThrownBy(
                () ->
                        director.validateAndConvert(
                                new AnimeMomentHookCreativePlan(
                                        30,
                                        noEnd
                                ),
                                windows(),
                                script
                        )
        ).hasMessageContaining(
                "exactly one END"
        );
    }

    @Test
    void movingScenesStillRequireTechnicallyValidSourceRanges() {
        List<AnimeMomentHookCreativeScene> invalidRange =
                List.of(
                        play(
                                0,
                                List.of("W01"),
                                0.0,
                                5.0
                        ),
                        narrationOverSource(
                                1,
                                List.of("W02"),
                                7.0,
                                7.0,
                                "NARRATION_0"
                        ),
                        end(
                                2,
                                "ENGAGEMENT_CLOSE"
                        )
                );

        assertThatThrownBy(
                () ->
                        director.validateAndConvert(
                                new AnimeMomentHookCreativePlan(
                                        35,
                                        invalidRange
                                ),
                                windows(),
                                script
                        )
        ).hasMessageContaining(
                "valid source range"
        );
    }

    @Test
    void rejectsMovingRangeWhenLineageOmitsCoveredWindow() {
        List<AnimeMomentHookCreativeScene> scenes =
                List.of(
                        play(
                                0,
                                List.of("W01"),
                                0.0,
                                6.0
                        ),
                        end(
                                1,
                                "ENGAGEMENT_CLOSE"
                        )
                );

        assertThatThrownBy(
                () ->
                        director.validateAndConvert(
                                new AnimeMomentHookCreativePlan(
                                        25,
                                        scenes
                                ),
                                windows(),
                                script
                        )
        ).hasMessageContaining(
                "must name every source window"
        );
    }

    @Test
    void convertsNarrationOverSourceToStaticNarrationWhenRangeIsTooShort() {
        List<AnimeMomentHookCreativeScene> scenes =
                List.of(
                        play(
                                0,
                                List.of("W01"),
                                0.0,
                                5.0
                        ),
                        new AnimeMomentHookCreativeScene(
                                1,
                                "NARRATION_OVER_SOURCE",
                                2,
                                List.of("W02"),
                                "NARRATION_0",
                                null,
                                null,
                                5.0,
                                7.0
                        ),
                        play(
                                2,
                                List.of("W02"),
                                7.0,
                                10.0
                        ),
                        play(
                                3,
                                List.of("W03"),
                                10.0,
                                15.0
                        ),
                        end(
                                4,
                                "ENGAGEMENT_CLOSE"
                        )
                );

        CreativePlan converted =
                director.validateAndConvert(
                        new AnimeMomentHookCreativePlan(
                                35,
                                scenes
                        ),
                        windows(),
                        script
                );

        assertThat(
                converted.scenes()
                        .get(1)
                        .type()
        ).isEqualTo(
                "NARRATION"
        );

        assertThat(
                converted.scenes()
                        .get(1)
                        .durationSeconds()
        ).isGreaterThanOrEqualTo(
                director.minimumPlannedNarrationSeconds(
                        script.narrationBlocks()
                                .get(0)
                )
        );
    }

    @Test
    void preservesNarrationOverSourceWhenRangeIsLongEnough() {
        List<AnimeSourceWindow> sourceWindows =
                List.of(
                        new AnimeSourceWindow(
                                "W01",
                                "DIALOGUE_RUN",
                                0,
                                5,
                                List.of(1L),
                                "setup dialogue",
                                null,
                                null
                        ),
                        new AnimeSourceWindow(
                                "W02",
                                "VISUAL_GAP",
                                5,
                                12,
                                List.of(),
                                "NO SUBTITLES",
                                "setup dialogue",
                                "reaction dialogue"
                        ),
                        new AnimeSourceWindow(
                                "W03",
                                "DIALOGUE_RUN",
                                12,
                                17,
                                List.of(2L),
                                "reaction dialogue",
                                null,
                                null
                        )
                );

        List<AnimeMomentHookCreativeScene> scenes =
                List.of(
                        play(
                                0,
                                List.of("W01"),
                                0.0,
                                5.0
                        ),
                        new AnimeMomentHookCreativeScene(
                                1,
                                "NARRATION_OVER_SOURCE",
                                7,
                                List.of("W02"),
                                "NARRATION_0",
                                null,
                                null,
                                5.0,
                                12.0
                        ),
                        play(
                                2,
                                List.of("W03"),
                                12.0,
                                17.0
                        ),
                        end(
                                3,
                                "ENGAGEMENT_CLOSE"
                        )
                );

        CreativePlan converted =
                director.validateAndConvert(
                        new AnimeMomentHookCreativePlan(
                                40,
                                scenes
                        ),
                        sourceWindows,
                        script
                );

        assertThat(
                converted.scenes()
        ).anyMatch(
                scene ->
                        "NARRATION_OVER_SOURCE".equals(
                                scene.type()
                        )
                                && "NARRATION_0".equals(
                                scene.scriptTextRef()
                        )
        );
    }

    @Test
    void trimsOverlappingSourceAndPlacesNarrationBeforeUpcomingSource() {
        AnimeMomentHookCreativePlan rawPlan =
                new AnimeMomentHookCreativePlan(
                        30,
                        List.of(
                                play(
                                        0,
                                        List.of("W01", "W02"),
                                        0.0,
                                        10.0
                                ),
                                new AnimeMomentHookCreativeScene(
                                        1,
                                        "NARRATION_OVER_SOURCE",
                                        4,
                                        List.of(),
                                        "NARRATION_0",
                                        null,
                                        null,
                                        null,
                                        null
                                ),
                                play(
                                        2,
                                        List.of("W02", "W03"),
                                        8.0,
                                        15.0
                                ),
                                end(3, "ENGAGEMENT_CLOSE")
                        )
                );

        AnimeMomentHookCreativePlan resolved =
                director.resolveApplicationOwnedMovingMetadata(
                        rawPlan,
                        windows(),
                        script,
                        null,
                        List.of()
                );

        AnimeMomentHookCreativeScene narrationScene =
                resolved.scenes().get(1);
        AnimeMomentHookCreativeScene secondSourceScene =
                resolved.scenes().get(2);

        assertThat(narrationScene.type()).isEqualTo("NARRATION");
        assertThat(narrationScene.sourceStartTimeSeconds()).isEqualTo(10.0);
        assertThat(narrationScene.sourceEndTimeSeconds()).isEqualTo(10.0);

        assertThat(secondSourceScene.type()).isEqualTo("PLAY_SOURCE");
        assertThat(secondSourceScene.sourceStartTimeSeconds()).isEqualTo(10.0);
        assertThat(secondSourceScene.sourceEndTimeSeconds()).isEqualTo(15.0);
    }

    @Test
    void anchorsStandaloneNarrationToUpcomingSourceFrameWhenTimingIsMissing() {
        AnimeMomentHookCreativePlan rawPlan =
                new AnimeMomentHookCreativePlan(
                        20,
                        List.of(
                                new AnimeMomentHookCreativeScene(
                                        0,
                                        "NARRATION",
                                        4,
                                        List.of(),
                                        "NARRATION_0",
                                        null,
                                        null,
                                        null,
                                        null
                                ),
                                play(
                                        1,
                                        List.of("W02"),
                                        5.0,
                                        10.0
                                ),
                                end(2, "ENGAGEMENT_CLOSE")
                        )
                );

        AnimeMomentHookCreativePlan resolved =
                director.resolveApplicationOwnedMovingMetadata(
                        rawPlan,
                        windows(),
                        script,
                        null,
                        List.of()
                );

        assertThat(resolved.scenes().get(0).type()).isEqualTo("NARRATION");
        assertThat(resolved.scenes().get(0).sourceStartTimeSeconds()).isEqualTo(5.0);
        assertThat(resolved.scenes().get(0).sourceEndTimeSeconds()).isEqualTo(5.0);
    }


    @Test
    void usesNonAnchorMovingFootageForHookNarrationWhenAvailable() {
        AnimeMomentHookStoryPlan storyPlan = new AnimeMomentHookStoryPlan(
                1L,
                2L,
                "setup -> reaction",
                List.of(
                        new AnimeMomentHookStoryBeat(
                                0,
                                "SOURCE_ANCHOR",
                                "SETUP",
                                1L,
                                1L,
                                "important setup",
                                "preserve original audio"
                        ),
                        new AnimeMomentHookStoryBeat(
                                1,
                                "SOURCE_ANCHOR",
                                "REACTION",
                                2L,
                                2L,
                                "important reaction",
                                "preserve original audio"
                        )
                )
        );

        SourceSegment first = new SourceSegment();
        first.setId(1L);
        first.setSegmentIndex(0);
        first.setStartTimeSeconds(0);
        first.setEndTimeSeconds(5);
        first.setText("setup dialogue");

        SourceSegment second = new SourceSegment();
        second.setId(2L);
        second.setSegmentIndex(1);
        second.setStartTimeSeconds(10);
        second.setEndTimeSeconds(15);
        second.setText("reaction dialogue");

        AnimeMomentHookCreativePlan rawPlan =
                new AnimeMomentHookCreativePlan(
                        20,
                        List.of(
                                new AnimeMomentHookCreativeScene(
                                        0,
                                        "NARRATION",
                                        4,
                                        List.of(),
                                        "HOOK",
                                        null,
                                        null,
                                        null,
                                        null
                                ),
                                play(
                                        1,
                                        List.of("W01"),
                                        0.0,
                                        5.0
                                ),
                                play(
                                        2,
                                        List.of("W03"),
                                        10.0,
                                        15.0
                                ),
                                end(3, "ENGAGEMENT_CLOSE")
                        )
                );

        AnimeMomentHookCreativePlan resolved =
                director.resolveApplicationOwnedMovingMetadata(
                        rawPlan,
                        windows(),
                        script,
                        storyPlan,
                        List.of(first, second)
                );

        AnimeMomentHookCreativeScene hook = resolved.scenes().get(0);

        assertThat(hook.type()).isEqualTo("NARRATION_OVER_SOURCE");
        assertThat(hook.sourceStartTimeSeconds()).isEqualTo(5.0);
        assertThat(hook.sourceEndTimeSeconds()).isGreaterThan(5.0);
        assertThat(hook.sourceEndTimeSeconds()).isLessThanOrEqualTo(10.0);
        assertThat(hook.sourceWindowIds()).containsExactly("W02");
    }

    @Test
    void narrationFitEstimatorRejectsObviouslyTooShortMovingCoverage() {
        int minimumSeconds =
                director.minimumPlannedNarrationSeconds(
                        "A longer narration sentence needs enough real time to be spoken clearly."
                );

        assertThat(
                minimumSeconds
        ).isGreaterThan(
                2
        );
    }

    private AnimeMomentHookCreativePlan validPlan() {
        return new AnimeMomentHookCreativePlan(
                35,
                validScenes()
        );
    }

    private List<AnimeMomentHookCreativeScene> validScenes() {
        return List.of(
                play(
                        0,
                        List.of("W01"),
                        0.0,
                        5.0
                ),
                play(
                        1,
                        List.of("W02"),
                        5.0,
                        10.0
                ),
                play(
                        2,
                        List.of("W03"),
                        10.0,
                        15.0
                ),
                end(
                        3,
                        "ENGAGEMENT_CLOSE"
                )
        );
    }

    private List<AnimeSourceWindow> windows() {
        return List.of(
                new AnimeSourceWindow(
                        "W01",
                        "DIALOGUE_RUN",
                        0,
                        5,
                        List.of(1L),
                        "setup dialogue",
                        null,
                        null
                ),
                new AnimeSourceWindow(
                        "W02",
                        "VISUAL_GAP",
                        5,
                        10,
                        List.of(),
                        "NO SUBTITLES",
                        "setup dialogue",
                        "reaction dialogue"
                ),
                new AnimeSourceWindow(
                        "W03",
                        "DIALOGUE_RUN",
                        10,
                        15,
                        List.of(2L),
                        "reaction dialogue",
                        null,
                        null
                )
        );
    }

    private AnimeMomentHookCreativeScene play(
            int order,
            List<String> windows,
            double start,
            double end
    ) {
        return new AnimeMomentHookCreativeScene(
                order,
                "PLAY_SOURCE",
                Math.max(
                        1,
                        (int) Math.ceil(
                                end - start
                        )
                ),
                windows,
                "NONE",
                null,
                null,
                start,
                end
        );
    }

    private AnimeMomentHookCreativeScene narration(
            int order,
            List<String> windows,
            double sourceTime,
            String scriptTextRef
    ) {
        return new AnimeMomentHookCreativeScene(
                order,
                "NARRATION",
                4,
                windows,
                scriptTextRef,
                null,
                null,
                sourceTime,
                null
        );
    }

    private AnimeMomentHookCreativeScene narrationOverSource(
            int order,
            List<String> windows,
            double start,
            double end,
            String scriptTextRef
    ) {
        return new AnimeMomentHookCreativeScene(
                order,
                "NARRATION_OVER_SOURCE",
                Math.max(
                        1,
                        (int) Math.ceil(
                                end - start
                        )
                ),
                windows,
                scriptTextRef,
                null,
                null,
                start,
                end
        );
    }

    private AnimeMomentHookCreativeScene end(
            int order,
            String ref
    ) {
        return new AnimeMomentHookCreativeScene(
                order,
                "END",
                4,
                List.of(),
                ref,
                null,
                null,
                null,
                null
        );
    }
}
