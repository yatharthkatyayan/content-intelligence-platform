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
}
