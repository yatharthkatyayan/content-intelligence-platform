package com.yatharth.contentplatform.content.video.quality;

public record QualityEvaluationResult(
        double qualityScore,
        double riskScore,
        boolean approved,
        String reason
) {
}