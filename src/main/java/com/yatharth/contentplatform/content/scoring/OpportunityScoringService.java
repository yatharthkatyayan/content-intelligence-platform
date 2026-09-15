package com.yatharth.contentplatform.content.scoring;

import com.yatharth.contentplatform.source.entity.SourceContent;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Set;

@Service
public class OpportunityScoringService {

    private static final OpportunityScoreWeights WEIGHTS =
            new OpportunityScoreWeights(
                    0.20,
                    0.20,
                    0.15,
                    0.20,
                    0.15,
                    0.10
            );

    private static final Set<String> AI_KEYWORDS = Set.of(
            "ai",
            "artificial intelligence",
            "agent",
            "agents",
            "agentic",
            "machine learning",
            "ml",
            "llm",
            "large language model",
            "generative ai",
            "genai",
            "gemini",
            "claude",
            "gpt",
            "openai",
            "anthropic",
            "deepmind",
            "coding agent",
            "autonomous coding",
            "ai coding",
            "ai model",
            "foundation model",
            "neural network",
            "automation",
            "copilot",
            "developer tools"
    );

    private static final Set<String> TECHNOLOGY_KEYWORDS = Set.of(
            "technology",
            "software",
            "developer",
            "developers",
            "programming",
            "coding",
            "code",
            "cloud",
            "aws",
            "azure",
            "google cloud",
            "kubernetes",
            "api",
            "database",
            "infrastructure",
            "devops",
            "cybersecurity",
            "computer",
            "engineering",
            "software engineering"
    );

    private static final Set<String> HIGH_TRANSFORMATION_KEYWORDS = Set.of(
            "explained",
            "how",
            "why",
            "explained:",
            "guide",
            "tutorial",
            "breakdown",
            "deep dive",
            "inside",
            "behind",
            "comparison",
            "compare",
            "future",
            "secret",
            "mistakes",
            "tips",
            "strategy",
            "architecture",
            "workflow",
            "stack"
    );

    private static final Set<String> HIGH_NOVELTY_KEYWORDS = Set.of(
            "new",
            "latest",
            "announced",
            "launch",
            "launched",
            "introducing",
            "first",
            "future",
            "breakthrough",
            "newly",
            "2026"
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

        double audienceFit = calculateAudienceFit(
                content,
                niche
        );

        double transformationPotential =
                calculateTransformationPotential(content);

        double novelty = calculateNovelty(content);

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

    /**
     * Measures current traction while accounting for how old the content is.
     *
     * A newly published video should not receive a severe penalty simply
     * because it has not had enough time to accumulate views.
     */
    private double calculateVirality(SourceContent content) {

        if (content.getViewCount() == null) {
            return 0.0;
        }

        long views = Math.max(0L, content.getViewCount());

        Instant publishedAt = content.getPublishedAt();

        if (publishedAt == null) {
            return calculateStaticVirality(views);
        }

        long hoursOld = Math.max(
                1L,
                Duration.between(
                        publishedAt,
                        Instant.now()
                ).toHours()
        );

        /*
         * Estimate views per hour instead of looking only at total views.
         * This makes fresh content comparable with older content.
         */
        double viewsPerHour =
                (double) views / hoursOld;

        if (viewsPerHour >= 10_000) {
            return 100.0;
        }

        if (viewsPerHour >= 5_000) {
            return 90.0;
        }

        if (viewsPerHour >= 2_000) {
            return 80.0;
        }

        if (viewsPerHour >= 1_000) {
            return 70.0;
        }

        if (viewsPerHour >= 500) {
            return 60.0;
        }

        if (viewsPerHour >= 200) {
            return 50.0;
        }

        if (viewsPerHour >= 50) {
            return 40.0;
        }

        return calculateStaticVirality(views);
    }

    private double calculateStaticVirality(long views) {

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

        long hoursOld = Math.max(
                0L,
                Duration.between(
                        publishedAt,
                        Instant.now()
                ).toHours()
        );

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

        if (hoursOld <= 336) {
            return 45.0;
        }

        return 30.0;
    }

    /**
     * Calculates semantic-ish relevance using domain keyword groups
     * rather than requiring exact matches against the niche string.
     *
     * This is intentionally deterministic and cheap. LLM-based semantic
     * analysis can be added later as a second-stage evaluator.
     */
    private double calculateTopicRelevance(
            SourceContent content,
            String niche
    ) {

        String searchText = buildSearchText(content);

        String normalizedNiche =
                niche == null
                        ? ""
                        : niche.toLowerCase(Locale.ROOT);

        List<String> nicheTerms =
                tokenizeNiche(normalizedNiche);

        int nicheMatches = countMatches(
                searchText,
                nicheTerms
        );

        int domainMatches = 0;

        if (normalizedNiche.contains("ai")) {
            domainMatches += countMatches(
                    searchText,
                    AI_KEYWORDS
            );
        }

        if (normalizedNiche.contains("technology")
                || normalizedNiche.contains("tech")) {
            domainMatches += countMatches(
                    searchText,
                    TECHNOLOGY_KEYWORDS
            );
        }

        /*
         * Strong domain evidence should contribute more than literal
         * niche-word matching.
         */
        double nicheScore =
                nicheTerms.isEmpty()
                        ? 0.0
                        : Math.min(
                        100.0,
                        (nicheMatches * 100.0)
                                / nicheTerms.size()
                );

        double domainScore =
                Math.min(
                        100.0,
                        domainMatches * 15.0
                );

        if (nicheScore == 0.0 && domainScore == 0.0) {
            return 20.0;
        }

        return Math.min(
                100.0,
                nicheScore * 0.35
                        + domainScore * 0.65
        );
    }

    private double calculateAudienceFit(
            SourceContent content,
            String niche
    ) {

        String searchText = buildSearchText(content);

        int aiMatches =
                countMatches(searchText, AI_KEYWORDS);

        int technologyMatches =
                countMatches(searchText, TECHNOLOGY_KEYWORDS);

        String normalizedNiche =
                niche == null
                        ? ""
                        : niche.toLowerCase(Locale.ROOT);

        if (normalizedNiche.contains("ai")
                && normalizedNiche.contains("technology")) {

            if (aiMatches >= 3 && technologyMatches >= 2) {
                return 95.0;
            }

            if (aiMatches >= 2 && technologyMatches >= 1) {
                return 90.0;
            }

            if (aiMatches >= 1 || technologyMatches >= 2) {
                return 80.0;
            }
        }

        return 70.0;
    }

    private double calculateTransformationPotential(
            SourceContent content
    ) {

        String searchText = buildSearchText(content);

        int matches =
                countMatches(
                        searchText,
                        HIGH_TRANSFORMATION_KEYWORDS
                );

        /*
         * Content that explains, compares, breaks down, or reveals
         * implementation details generally gives us more material
         * for an original transformed video.
         */
        if (matches >= 6) {
            return 95.0;
        }

        if (matches >= 4) {
            return 90.0;
        }

        if (matches >= 2) {
            return 80.0;
        }

        if (matches >= 1) {
            return 70.0;
        }

        return 55.0;
    }

    private double calculateNovelty(
            SourceContent content
    ) {

        String searchText = buildSearchText(content);

        int matches =
                countMatches(
                        searchText,
                        HIGH_NOVELTY_KEYWORDS
                );

        if (matches >= 3) {
            return 90.0;
        }

        if (matches >= 2) {
            return 80.0;
        }

        if (matches >= 1) {
            return 70.0;
        }

        return 60.0;
    }

    private String buildSearchText(
            SourceContent content
    ) {

        return (
                safe(content.getTitle())
                        + " "
                        + safe(content.getDescription())
                        + " "
                        + safe(content.getAuthorName())
        ).toLowerCase(Locale.ROOT);
    }

    private List<String> tokenizeNiche(
            String niche
    ) {

        if (niche == null || niche.isBlank()) {
            return List.of();
        }

        List<String> terms = new ArrayList<>();

        for (String term : niche.split("\\s+")) {
            String normalized =
                    term.trim()
                            .toLowerCase(Locale.ROOT);

            if (!normalized.isBlank()
                    && !normalized.equals("and")
                    && !normalized.equals("or")) {
                terms.add(normalized);
            }
        }

        return terms;
    }

    private int countMatches(
            String text,
            Iterable<String> keywords
    ) {

        int matches = 0;

        for (String keyword : keywords) {

            if (keyword == null || keyword.isBlank()) {
                continue;
            }

            if (text.contains(
                    keyword.toLowerCase(Locale.ROOT)
            )) {
                matches++;
            }
        }

        return matches;
    }

    private String safe(String value) {
        return value == null ? "" : value;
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