package com.yatharth.contentplatform.content.anime.moment.creative.editorial;

import java.util.List;

public record AnimeMomentHookEditorialCreativeTimeline(
        int sourceOrder,
        String candidateKey,
        String sourceFingerprint,
        String contextFingerprint,
        String editorialPackageVersion,
        String scriptVersion,
        String model,
        Integer targetShortSeconds,
        double storyStartSeconds,
        double storyEndSeconds,
        List<Unit> units
) {

    public record Unit(
            int order,
            String type,
            String preferredSceneType,
            String fallbackSceneType,
            String anchorKey,
            String afterAnchorKey,
            String beforeAnchorKey,
            double sourceStartTimeSeconds,
            double sourceEndTimeSeconds,
            double availableSourceSeconds,
            boolean movingWindowAvailable,
            Integer estimatedNarrationSeconds,
            boolean movingWindowFitsNarration,
            List<Long> sourceSegmentIds,
            String resolution,
            String selectionPolicy,
            String narrationText,
            String storyPurpose,
            String anchorRole,
            String anchorImportance,
            boolean preserveOriginalAudio,
            boolean mustExperience
    ) {
    }
}
