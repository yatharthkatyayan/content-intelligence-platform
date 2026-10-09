package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanSubmission;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import org.junit.jupiter.api.Test;
import java.util.List;
import static org.assertj.core.api.Assertions.*;

class AnimeMomentHookReactionTransportTests {
    @Test
    void carriesOriginalDubReactionWithoutChangingSceneAndRejectsClipOverrun() {
        var clip = new CreativeScene(11, "PLAY_SOURCE", 7, List.of(),
                null, "NONE", null, null, false, "NORMAL")
                .withResolvedSourceTiming(1143.49, 1150.4, null);
        var base = new CreativeRenderRequest("local-media:///episode.mkv",
                List.of(clip), "short.mp4");
        var insert = new AnimeMomentHookFinalEditorialPlanSubmission.SourceReactionInsert(
                1146.228, 1150.4, 1138.0, "PORTRAIT_CENTER");
        var scene = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                11, "SOURCE_AUDIO", 1143.49, 1150.4, null, null, null,
                "NORMAL", "FIT_BLUR", "real dub", false, false, List.of(), insert);
        var out = AnimeMomentHookPipelineService.withVideoReactionInserts(
                base, List.of(scene));
        assertThat(out.scenes()).containsExactly(clip);
        assertThat(out.sourceUrl()).isEqualTo(base.sourceUrl());
        assertThat(out.narrationPlaybackRate()).isEqualTo(base.narrationPlaybackRate());
        assertThat(out.videoReactionInserts()).hasSize(1);
        assertThat(out.videoReactionInserts().get(0).visualSourceStartTimeSeconds())
                .isEqualTo(1138.0);
        var bad = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                11, "SOURCE_AUDIO", 1143.49, 1150.4, null, null, null,
                "NORMAL", "FIT_BLUR", "real dub", false, false, List.of(),
                new AnimeMomentHookFinalEditorialPlanSubmission.SourceReactionInsert(
                        1146.228, 1150.9, 1138.0, "PORTRAIT_CENTER"));
        assertThatThrownBy(() -> AnimeMomentHookPipelineService.withVideoReactionInserts(
                base, List.of(bad))).isInstanceOf(IllegalStateException.class);
    }
    @Test
    void preservesThreeExactPortraitFocusDecisionsWithoutCachedShotOverrides() {
        var clip = new CreativeScene(3, "NARRATION_OVER_SOURCE", 5, List.of(),
                null, "FINAL_NARRATION_3", "And in this courtroom, a death sentence becomes an actual weapon.",
                "And in this courtroom, a death sentence becomes an actual weapon.",
                false, "NORMAL").withResolvedSourceTiming(973.0, 977.85, null);
        var base = new CreativeRenderRequest("local-media:///episode.mkv",
                List.of(clip), "short.mp4", "FIT_BLUR", "SCENE",
                "24000/1001", 1.25, null, null, null,
                "PREMIUM_SDR_MAX_RICH", "STANDARD_1080");
        var manual = List.of(
                new AnimeMomentHookFinalEditorialPlanSubmission.ManualShotEdit(
                        973.0, 975.4, "PORTRAIT_RIGHT", 0.72, "STATIC"),
                new AnimeMomentHookFinalEditorialPlanSubmission.ManualShotEdit(
                        975.4, 976.6, "PORTRAIT_LEFT", 0.30, "STATIC"),
                new AnimeMomentHookFinalEditorialPlanSubmission.ManualShotEdit(
                        976.6, 977.85, "PORTRAIT_CENTER", 0.52, "STATIC"));
        var scene = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                3, "NARRATION_OVER_SOURCE", 973.0, 977.85, null, 5,
                "And in this courtroom, a death sentence becomes an actual weapon.",
                "NORMAL", "PORTRAIT_CENTER", "real glowing sword",
                false, false, List.of(), null, manual);
        var mapped = AnimeMomentHookPipelineService.withFinalEditorialShotEdits(
                base, List.of(scene));
        assertThat(mapped.videoShotEdits()).hasSize(3);
        assertThat(mapped.videoShotEdits()).extracting("focusX")
                .containsExactly(0.72, 0.30, 0.52);
        assertThat(mapped.videoShotEdits()).extracting("framing")
                .containsExactly("PORTRAIT_RIGHT", "PORTRAIT_LEFT", "PORTRAIT_CENTER");
        assertThat(mapped.pictureGrade()).isEqualTo("PREMIUM_SDR_MAX_RICH");
        assertThat(mapped.renderProfile()).isEqualTo("STANDARD_1080");
        assertThat(mapped.scenes()).containsExactly(clip);

        var missingLast = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                3, "NARRATION_OVER_SOURCE", 973.0, 977.85, null, 5,
                "And in this courtroom, a death sentence becomes an actual weapon.",
                "NORMAL", "PORTRAIT_CENTER", "unsafe incomplete crop",
                false, false, List.of(), null, manual.subList(0, 2));
        assertThatThrownBy(() ->
                AnimeMomentHookPipelineService.withFinalEditorialShotEdits(
                        base, List.of(missingLast)))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("entire materialized source");
    }

    @Test
    void finalPlanPreservesUneditedWideSourceWithoutAutomaticCrop() {
        var wide = new CreativeScene(6, "NARRATION_OVER_SOURCE", 4, List.of(),
                null, "FINAL_NARRATION_6", "But when the fight keeps going",
                "But when the fight keeps going", false, "NORMAL")
                .withResolvedSourceTiming(1061.2, 1065.2, null);
        var request = new CreativeRenderRequest("local-media:///episode.mkv",
                List.of(wide), "short.mp4", "FIT_BLUR", "SCENE",
                "24000/1001", 1.25, null, null, null,
                "PREMIUM_SDR_MAX_RICH", "STANDARD_1080");
        var external = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                6, "NARRATION_OVER_SOURCE", 1061.2, 1065.2, null, 4,
                "But when the fight keeps going", "NORMAL", "FIT_BLUR", "both fighters");
        var output = AnimeMomentHookPipelineService.withFinalEditorialShotEdits(
                request, List.of(external));
        assertThat(output.videoShotEdits()).isNull();
        assertThat(output.scenes().get(0).sourceStartTimeSeconds())
                .isEqualTo(1061.2);
    }

}
