package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import java.time.Instant;

public record AnimeMomentHookFinalEditorialPlanResponse(
        Long sourceContentId,
        String sourceFingerprint,
        String contextFingerprint,
        String candidateKey,
        String editorialPackageVersion,
        String scriptVersion,
        String finalPlanVersion,
        String model,
        String candidateFingerprint,
        String scriptFingerprint,
        Integer targetShortSeconds,
        Double storyStartSeconds,
        Double storyEndSeconds,
        AnimeMomentHookFinalEditorialPlanSubmission plan,
        Instant createdAt,
        Instant updatedAt
) {
}
