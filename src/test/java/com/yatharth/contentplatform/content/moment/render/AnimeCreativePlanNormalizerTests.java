package com.yatharth.contentplatform.content.moment.render;

import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

class AnimeCreativePlanNormalizerTests {

    @Test
    void trimsForwardOverlapBetweenBothMovingSceneTypes() {
        AnimeCreativePlanNormalizer normalizer = new AnimeCreativePlanNormalizer();
        List<CreativeScene> scenes = normalizer.normalize(List.of(
                scene(0, "PLAY_SOURCE", 1343.0, 1370.0),
                scene(1, "NARRATION_OVER_SOURCE", 1369.8, 1375.0)
        ));

        assertThat(scenes.get(1).sourceStartTimeSeconds()).isEqualTo(1370.0);
        assertThat(scenes.get(1).type()).isEqualTo("NARRATION_OVER_SOURCE");
    }

    private CreativeScene scene(int order, String type, double start, double end) {
        String narration = "NARRATION_OVER_SOURCE".equals(type) ? "The attack changed everything." : null;
        return new CreativeScene(order, type, 5, List.of(), null,
                narration == null ? "NONE" : "NARRATION_0", narration, narration,
                false, "NORMAL", null, null, null, null,
                start, end, null, null, null, null, null);
    }
}
