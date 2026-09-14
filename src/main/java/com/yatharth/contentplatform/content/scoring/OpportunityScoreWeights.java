package com.yatharth.contentplatform.content.scoring;

public record OpportunityScoreWeights(
        double virality,
        double audienceFit,
        double freshness,
        double topicRelevance,
        double transformationPotential,
        double novelty
) {
}