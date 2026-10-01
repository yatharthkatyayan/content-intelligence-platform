package com.yatharth.contentplatform.content.anime.moment.creative.editorial;

import com.yatharth.contentplatform.content.moment.creative.CreativePlan;

public record AnimeMomentHookEditorialCreativePlanMaterialization(
        int sourceOrder,
        String candidateKey,
        String sourceFingerprint,
        String contextFingerprint,
        String editorialPackageVersion,
        String scriptVersion,
        String model,
        Integer targetShortSeconds,
        AnimeMomentHookEditorialCreativeTimeline timeline,
        AnimeMomentHookEditorialCreativeSelectionPlan selection,
        CreativePlan creativePlan
) {
}
