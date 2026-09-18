package com.yatharth.contentplatform.content.idea.selection;

import java.util.List;

public record IdeaSelectionResult(
        Long selectedIdeaId,
        List<IdeaEvaluation> evaluations
) {

    public record IdeaEvaluation(
            Long ideaId,
            double sourceGroundingScore,
            double originalityScore,
            double audienceFitScore,
            double transformationScore,
            double overallScore,
            String reason
    ) {
    }
}