package com.yatharth.contentplatform.content.moment.render;

import com.yatharth.contentplatform.content.moment.creative.CreativeFramingMode;
import com.yatharth.contentplatform.content.moment.creative.CreativeImageMotion;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.creative.CreativeVisual;
import com.yatharth.contentplatform.content.moment.creative.CreativeVisualType;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

class AnimeCreativePlanNormalizerTests {

    @Test
    void trimsForwardOverlapBetweenBothMovingSceneTypes() {
        AnimeCreativePlanNormalizer normalizer = new AnimeCreativePlanNormalizer();
        List<CreativeScene> scenes = normalizer.normalize(List.of(
                scene(0, "PLAY_SOURCE", 1343.0, 1370.0, CreativeFramingMode.FIT_BLUR),
                scene(1, "NARRATION_OVER_SOURCE", 1369.8, 1375.0, CreativeFramingMode.FIT_BLUR)
        ));

        assertThat(scenes.get(1).sourceStartTimeSeconds()).isEqualTo(1370.0);
        assertThat(scenes.get(1).type()).isEqualTo("NARRATION_OVER_SOURCE");
    }

    @Test
    void doesNotMergeAdjacentPlaySourceScenesWithDifferentFraming() {
        AnimeCreativePlanNormalizer normalizer = new AnimeCreativePlanNormalizer();

        List<CreativeScene> scenes = normalizer.normalize(List.of(
                scene(0, "PLAY_SOURCE", 10.0, 14.0, CreativeFramingMode.PORTRAIT_CENTER),
                scene(1, "PLAY_SOURCE", 14.0, 18.0, CreativeFramingMode.FIT_BLUR)
        ));

        assertThat(scenes).hasSize(2);
        assertThat(scenes.get(0).visual().framing())
                .isEqualTo(CreativeFramingMode.PORTRAIT_CENTER);
        assertThat(scenes.get(1).visual().framing())
                .isEqualTo(CreativeFramingMode.FIT_BLUR);
    }

    @Test
    void stillMergesAdjacentPlaySourceScenesWhenFramingMatches() {
        AnimeCreativePlanNormalizer normalizer = new AnimeCreativePlanNormalizer();

        List<CreativeScene> scenes = normalizer.normalize(List.of(
                scene(0, "PLAY_SOURCE", 10.0, 14.0, CreativeFramingMode.PORTRAIT_CENTER),
                scene(1, "PLAY_SOURCE", 14.0, 18.0, CreativeFramingMode.PORTRAIT_CENTER)
        ));

        assertThat(scenes).hasSize(1);
        assertThat(scenes.get(0).sourceStartTimeSeconds()).isEqualTo(10.0);
        assertThat(scenes.get(0).sourceEndTimeSeconds()).isEqualTo(18.0);
        assertThat(scenes.get(0).visual().framing())
                .isEqualTo(CreativeFramingMode.PORTRAIT_CENTER);
    }


    @Test
    void preservingEditorialBoundariesDoesNotMergeAdjacentPlaySourceScenes() {
        AnimeCreativePlanNormalizer normalizer = new AnimeCreativePlanNormalizer();

        List<CreativeScene> scenes =
                normalizer.normalizePreservingEditorialBoundaries(List.of(
                        scene(0, "PLAY_SOURCE", 10.0, 14.0, CreativeFramingMode.PORTRAIT_CENTER),
                        scene(1, "PLAY_SOURCE", 14.0, 18.0, CreativeFramingMode.PORTRAIT_CENTER)
                ));

        assertThat(scenes).hasSize(2);
        assertThat(scenes.get(0).sourceStartTimeSeconds()).isEqualTo(10.0);
        assertThat(scenes.get(0).sourceEndTimeSeconds()).isEqualTo(14.0);
        assertThat(scenes.get(1).sourceStartTimeSeconds()).isEqualTo(14.0);
        assertThat(scenes.get(1).sourceEndTimeSeconds()).isEqualTo(18.0);
    }

    private CreativeScene scene(
            int order,
            String type,
            double start,
            double end,
            CreativeFramingMode framing
    ) {
        String narration = "NARRATION_OVER_SOURCE".equals(type)
                ? "The attack changed everything."
                : null;
        CreativeVisual visual = new CreativeVisual(
                CreativeVisualType.VIDEO,
                null,
                framing,
                CreativeImageMotion.STATIC
        );
        return new CreativeScene(order, type, 5, List.of(), null,
                narration == null ? "NONE" : "NARRATION_0", narration, narration,
                false, "NORMAL", null, null, null, null,
                start, end, null, null, null, null, visual);
    }
}
