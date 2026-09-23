package com.yatharth.contentplatform.content.generation.visual.quality;

public record VisualAssetEvaluation(
        String assetId,
        String observedDescription,
        double storyFitScore,
        double visualQualityScore,
        double moodFitScore,
        double retentionPotentialScore,
        boolean unsettlingOrOffTone,
        boolean approvedForUse,
        String rejectionReason
) {

    public double overallScore() {
        return storyFitScore * 0.35
                + visualQualityScore * 0.25
                + moodFitScore * 0.25
                + retentionPotentialScore * 0.15;
    }
}
