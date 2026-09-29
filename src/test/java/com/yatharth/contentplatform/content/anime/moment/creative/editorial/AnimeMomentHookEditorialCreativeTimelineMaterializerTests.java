package com.yatharth.contentplatform.content.anime.moment.creative.editorial;

import com.yatharth.contentplatform.content.anime.moment.AnimeMomentHookCandidateDefinition;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission;
import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterialization;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptSubmission;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class AnimeMomentHookEditorialCreativeTimelineMaterializerTests {

    private final AnimeMomentHookEditorialCreativeTimelineMaterializer materializer =
            new AnimeMomentHookEditorialCreativeTimelineMaterializer();

    @Test
    void materializesAuthoritativeSourceAndNarrationRegionsWithoutChangingBeatOrder() {
        AnimeMomentHookCandidateDefinition definition = definition(
                0.0,
                50.0,
                List.of(
                        anchor("setup", 10.0, 15.0, true, true),
                        anchor("supporting", 20.0, 30.0, false, false),
                        anchor("payoff", 40.0, 50.0, true, true)
                )
        );

        AnimeMomentHookEditorialScriptSubmission submission = script(
                List.of(
                        beat(0, "SOURCE_AUDIO", "setup", null, null, null),
                        beat(1, "NARRATION", null, "setup", "supporting", "Explain the supporting section."),
                        beat(2, "NARRATION", null, "supporting", "payoff", "Bridge into the payoff."),
                        beat(3, "SOURCE_AUDIO", "payoff", null, null, null)
                )
        );

        AnimeMomentHookEditorialCreativeTimeline result = materializer.materialize(
                definition,
                scriptMaterialization(definition, submission),
                List.of(
                        segment(1L, 10, 15),
                        segment(2L, 20, 25),
                        segment(3L, 25, 30),
                        segment(4L, 31, 38),
                        segment(5L, 40, 50)
                )
        );

        assertThat(result.units())
                .extracting(AnimeMomentHookEditorialCreativeTimeline.Unit::type)
                .containsExactly(
                        "SOURCE_AUDIO_REGION",
                        "NARRATION_REGION",
                        "NARRATION_REGION",
                        "SOURCE_AUDIO_REGION"
                );

        assertThat(result.units().get(0).sourceStartTimeSeconds()).isEqualTo(10.0);
        assertThat(result.units().get(0).sourceEndTimeSeconds()).isEqualTo(15.0);
        assertThat(result.units().get(0).preferredSceneType()).isEqualTo("PLAY_SOURCE");

        assertThat(result.units().get(1).sourceStartTimeSeconds()).isEqualTo(15.0);
        assertThat(result.units().get(1).sourceEndTimeSeconds()).isEqualTo(30.0);
        assertThat(result.units().get(1).resolution())
                .isEqualTo("BETWEEN_ANCHORS_INCLUDES_UNPRESERVED_BEFORE_ANCHOR");
        assertThat(result.units().get(1).sourceSegmentIds())
                .containsExactly(2L, 3L);
        assertThat(result.units().get(1).movingWindowFitsNarration()).isTrue();
        assertThat(result.units().get(1).selectionPolicy())
                .isEqualTo("USE_MOVING_FOOTAGE_WITHIN_REGION");

        assertThat(result.units().get(2).sourceStartTimeSeconds()).isEqualTo(30.0);
        assertThat(result.units().get(2).sourceEndTimeSeconds()).isEqualTo(40.0);
        assertThat(result.units().get(2).resolution())
                .isEqualTo("BETWEEN_ADJACENT_ANCHORS");
        assertThat(result.units().get(2).sourceSegmentIds())
                .containsExactly(4L);

        assertThat(result.units().get(3).anchorKey()).isEqualTo("payoff");
        assertThat(result.units().get(3).preserveOriginalAudio()).isTrue();
        assertThat(result.units().get(3).mustExperience()).isTrue();
    }

    @Test
    void marksOpeningNarrationForStaticFallbackWhenStoryStartsOnProtectedAnchor() {
        AnimeMomentHookCandidateDefinition definition = definition(
                0.0,
                20.0,
                List.of(
                        anchor("setup", 0.0, 5.0, true, true),
                        anchor("payoff", 10.0, 20.0, true, true)
                )
        );

        AnimeMomentHookEditorialScriptSubmission submission = script(
                List.of(
                        beat(0, "NARRATION", null, null, "setup", "Opening narration."),
                        beat(1, "SOURCE_AUDIO", "setup", null, null, null),
                        beat(2, "SOURCE_AUDIO", "payoff", null, null, null)
                )
        );

        AnimeMomentHookEditorialCreativeTimeline result = materializer.materialize(
                definition,
                scriptMaterialization(definition, submission),
                List.of(segment(1L, 0, 5), segment(2L, 10, 20))
        );

        AnimeMomentHookEditorialCreativeTimeline.Unit opening = result.units().getFirst();

        assertThat(opening.type()).isEqualTo("NARRATION_REGION");
        assertThat(opening.preferredSceneType()).isEqualTo("NARRATION_OVER_SOURCE");
        assertThat(opening.fallbackSceneType()).isEqualTo("NARRATION");
        assertThat(opening.sourceStartTimeSeconds()).isEqualTo(0.0);
        assertThat(opening.sourceEndTimeSeconds()).isEqualTo(0.0);
        assertThat(opening.movingWindowAvailable()).isFalse();
        assertThat(opening.movingWindowFitsNarration()).isFalse();
        assertThat(opening.estimatedNarrationSeconds()).isPositive();
        assertThat(opening.resolution()).contains("STATIC_FALLBACK_REQUIRED");
        assertThat(opening.selectionPolicy())
                .isEqualTo("USE_STATIC_FRAME_FALLBACK_WITHIN_OR_AT_REGION_BOUNDARY");
    }

    @Test
    void rejectsScriptMaterializationFromDifferentContext() {
        AnimeMomentHookCandidateDefinition definition = definition(
                0.0,
                20.0,
                List.of(
                        anchor("setup", 0.0, 5.0, true, true),
                        anchor("payoff", 10.0, 20.0, true, true)
                )
        );

        AnimeMomentHookEditorialScriptSubmission submission = script(
                List.of(
                        beat(0, "SOURCE_AUDIO", "setup", null, null, null),
                        beat(1, "SOURCE_AUDIO", "payoff", null, null, null)
                )
        );

        AnimeMomentHookEditorialScriptMaterialization stale =
                new AnimeMomentHookEditorialScriptMaterialization(
                        0,
                        "candidate-1",
                        "source",
                        "different-context",
                        "anime-moment-hook-editorial-v1",
                        "anime-moment-hook-editorial-script-v1",
                        "gpt-5.6-sol",
                        90,
                        new AnimeMomentHookScript("Title", "", List.of(), "", 0),
                        submission
                );

        assertThatThrownBy(() -> materializer.materialize(
                definition,
                stale,
                List.of()
        )).isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("contextFingerprint");
    }

    private AnimeMomentHookCandidateDefinition definition(
            double storyStart,
            double storyEnd,
            List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors
    ) {
        AnimeMomentHookEditorialPackageSubmission.Candidate candidate =
                new AnimeMomentHookEditorialPackageSubmission.Candidate(
                        "candidate-1",
                        "Title",
                        "Hook",
                        storyStart,
                        storyEnd,
                        "Story",
                        "HYPE",
                        "Why",
                        90,
                        anchors,
                        List.of(),
                        anchors.stream()
                                .filter(AnimeMomentHookEditorialPackageSubmission.Anchor::mustExperience)
                                .map(AnimeMomentHookEditorialPackageSubmission.Anchor::anchorKey)
                                .toList()
                );

        return new AnimeMomentHookCandidateDefinition(
                0,
                "candidate-1",
                new CandidateMoment(List.of(1L, 2L), "why", "HYPE", null),
                new AnimeMomentHookStoryPlan(1L, 2L, "Story", List.of()),
                candidate,
                "source",
                "context",
                "gpt-5.6-sol"
        );
    }

    private AnimeMomentHookEditorialPackageSubmission.Anchor anchor(
            String key,
            double start,
            double end,
            boolean preserveAudio,
            boolean mustExperience
    ) {
        return new AnimeMomentHookEditorialPackageSubmission.Anchor(
                key,
                "SETUP",
                start,
                end,
                key,
                mustExperience ? "REQUIRED" : "SUPPORTING",
                preserveAudio,
                mustExperience
        );
    }

    private AnimeMomentHookEditorialScriptSubmission script(
            List<AnimeMomentHookEditorialScriptSubmission.Beat> beats
    ) {
        return new AnimeMomentHookEditorialScriptSubmission(
                "source",
                "context",
                "candidate-1",
                "Title",
                "Opening",
                "Policy",
                90,
                beats,
                "Closing"
        );
    }

    private AnimeMomentHookEditorialScriptMaterialization scriptMaterialization(
            AnimeMomentHookCandidateDefinition definition,
            AnimeMomentHookEditorialScriptSubmission script
    ) {
        return new AnimeMomentHookEditorialScriptMaterialization(
                definition.sourceOrder(),
                definition.candidateKey(),
                definition.sourceFingerprint(),
                definition.contextFingerprint(),
                "anime-moment-hook-editorial-v1",
                "anime-moment-hook-editorial-script-v1",
                definition.model(),
                script.targetShortSeconds(),
                new AnimeMomentHookScript("Title", "", List.of(), "", 0),
                script
        );
    }

    private AnimeMomentHookEditorialScriptSubmission.Beat beat(
            int order,
            String type,
            String anchorKey,
            String afterAnchorKey,
            String beforeAnchorKey,
            String narrationText
    ) {
        return new AnimeMomentHookEditorialScriptSubmission.Beat(
                order,
                type,
                anchorKey,
                afterAnchorKey,
                beforeAnchorKey,
                narrationText,
                "purpose-" + order
        );
    }

    private SourceSegment segment(
            long id,
            int start,
            int end
    ) {
        SourceSegment segment = new SourceSegment();
        segment.setId(id);
        segment.setStartTimeSeconds(start);
        segment.setEndTimeSeconds(end);
        segment.setText("segment-" + id);
        return segment;
    }
}
