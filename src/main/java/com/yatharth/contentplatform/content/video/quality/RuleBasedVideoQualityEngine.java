package com.yatharth.contentplatform.content.video.quality;

import com.yatharth.contentplatform.content.video.entity.Video;
import org.springframework.stereotype.Component;

@Component
public class RuleBasedVideoQualityEngine implements VideoQualityEngine {

    @Override
    public QualityEvaluationResult evaluate(Video video) {

        double qualityScore = calculateQualityScore(video);
        double riskScore = calculateRiskScore(video);

        boolean approved =
                qualityScore >= 70.0
                        && riskScore <= 30.0;

        String reason;

        if (approved) {
            reason = "Video passed quality and risk checks";
        } else if (qualityScore < 70.0) {
            reason = "Video quality score is below the required threshold";
        } else {
            reason = "Video risk score is above the allowed threshold";
        }

        return new QualityEvaluationResult(
                qualityScore,
                riskScore,
                approved,
                reason
        );
    }

    private double calculateQualityScore(Video video) {

        double score = 100.0;

        if (video.getTitle() == null ||
                video.getTitle().isBlank()) {
            score -= 30;
        }

        if (video.getDurationSeconds() <= 0) {
            score -= 40;
        }

        if (video.getFilePath() == null ||
                video.getFilePath().isBlank()) {
            score -= 30;
        }

        return Math.max(0.0, score);
    }

    private double calculateRiskScore(Video video) {

        /*
         * No AI risk analysis yet.
         *
         * We start with zero risk and will replace this
         * with actual content-risk analysis later.
         */
        return 0.0;
    }
}