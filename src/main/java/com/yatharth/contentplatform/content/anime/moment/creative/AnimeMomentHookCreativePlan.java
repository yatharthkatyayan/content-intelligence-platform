package com.yatharth.contentplatform.content.anime.moment.creative;

import java.util.List;

public record AnimeMomentHookCreativePlan(
        Integer estimatedDurationSeconds,
        List<AnimeMomentHookCreativeScene> scenes
) {
}
