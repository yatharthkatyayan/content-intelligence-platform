package com.yatharth.contentplatform.content.scoring;

import com.yatharth.contentplatform.source.entity.SourceContent;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.Instant;

@Service
public class OpportunityScoringService {

    private static final OpportunityScoreWeights WEIGHTS =
            new OpportunityScoreWeights(
                    0.25,
                    0.20,
                    0.15,
                    0.15,
                    0.15,
                    0.10
            );

    public ScoreResult calculate(
            SourceContent content,
            String niche
    ) {

        double virality = calculateVirality(content);

        double freshness = calculateFreshness(
                content.getPublishedAt()
        );

        double topicRelevance = calculateTopicRelevance(
                content,
                niche
        );

        double audienceFit = 70.0;

        double transformationPotential = 70.0;

        double novelty = 60.0;

        double riskPenalty = 0.0;

        double score =
                virality * WEIGHTS.virality()
                        + audienceFit * WEIGHTS.audienceFit()
                        + freshness * WEIGHTS.freshness()
                        + topicRelevance * WEIGHTS.topicRelevance()
                        + transformationPotential
                        * WEIGHTS.transformationPotential()
                        + novelty * WEIGHTS.novelty()
                        - riskPenalty;

        return new ScoreResult(
                virality,
                audienceFit,
                freshness,
                topicRelevance,
                transformationPotential,
                novelty,
                riskPenalty,
                Math.max(0.0, Math.min(100.0, score))
        );
    }

    private double calculateVirality(SourceContent content) {

        if (content.getViewCount() == null) {
            return 0.0;
        }

        long views = content.getViewCount();

        if (views >= 1_000_000) {
            return 100.0;
        }

        if (views >= 500_000) {
            return 90.0;
        }

        if (views >= 100_000) {
            return 80.0;
        }

        if (views >= 50_000) {
            return 70.0;
        }

        if (views >= 10_000) {
            return 55.0;
        }

        return 30.0;
    }

    private double calculateFreshness(Instant publishedAt) {

        if (publishedAt == null) {
            return 0.0;
        }

        long hoursOld = Duration.between(
                publishedAt,
                Instant.now()
        ).toHours();

        if (hoursOld <= 6) {
            return 100.0;
        }

        if (hoursOld <= 24) {
            return 90.0;
        }

        if (hoursOld <= 72) {
            return 75.0;
        }

        if (hoursOld <= 168) {
            return 60.0;
        }

        return 30.0;
    }

    private double calculateTopicRelevance(
            SourceContent content,
            String niche
    ) {

        String searchText = (
                content.getTitle() + " "
                        + (content.getDescription() == null
                        ? ""
                        : content.getDescription())
        ).toLowerCase();

        String[] keywords = niche
                .toLowerCase()
                .split("\\s+");

        long matches = 0;

        for (String keyword : keywords) {
            if (!keyword.isBlank()
                    && searchText.contains(keyword)) {
                matches++;
            }
        }

        if (keywords.length == 0) {
            return 0.0;
        }

        return Math.min(
                100.0,
                (matches * 100.0) / keywords.length
        );
    }

    public record ScoreResult(
            double virality,
            double audienceFit,
            double freshness,
            double topicRelevance,
            double transformationPotential,
            double novelty,
            double riskPenalty,
            double opportunityScore
    ) {
    }
}