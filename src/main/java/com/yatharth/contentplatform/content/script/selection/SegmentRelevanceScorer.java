package com.yatharth.contentplatform.content.script.selection;

import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.springframework.stereotype.Component;

import java.util.*;
import java.util.stream.Collectors;

@Component
public class SegmentRelevanceScorer {

    private static final int MAX_SEGMENTS_FOR_AI = 30;

    public List<SourceSegment> selectCandidates(
            Script script,
            List<SourceSegment> sourceSegments
    ) {

        if (sourceSegments == null || sourceSegments.isEmpty()) {
            return List.of();
        }

        if (sourceSegments.size() <= MAX_SEGMENTS_FOR_AI) {
            return sourceSegments;
        }

        Set<String> scriptKeywords =
                extractKeywords(script);

        return sourceSegments.stream()
                .map(segment ->
                        new ScoredSegment(
                                segment,
                                calculateScore(
                                        segment,
                                        scriptKeywords
                                )
                        )
                )
                .sorted(
                        Comparator.comparingDouble(
                                ScoredSegment::score
                        ).reversed()
                )
                .limit(MAX_SEGMENTS_FOR_AI)
                .map(ScoredSegment::segment)
                .sorted(
                        Comparator.comparing(
                                SourceSegment::getSegmentIndex
                        )
                )
                .toList();
    }

    /**
     * Calculates deterministic lexical relevance between a source
     * segment and the generated script.
     *
     * The score is normalized to the range 0.0 - 1.0.
     */
    public double calculateRelevance(
            Script script,
            SourceSegment segment
    ) {

        if (script == null || segment == null) {
            return 0.0;
        }

        Set<String> scriptKeywords =
                extractKeywords(script);

        return calculateScore(
                segment,
                scriptKeywords
        );
    }

    /**
     * Combines the AI semantic relevance score with the
     * deterministic lexical relevance score.
     *
     * AI receives the larger weight because it understands
     * semantic meaning better than simple keyword matching.
     */
    public double combineScores(
            double aiScore,
            double deterministicScore
    ) {

        double normalizedAiScore =
                Math.max(
                        0.0,
                        Math.min(100.0, aiScore)
                ) / 100.0;

        double combined =
                (normalizedAiScore * 0.70)
                        + (deterministicScore * 0.30);

        return combined * 100.0;
    }

    /**
     * Selects the strongest deterministic fallback segments.
     *
     * This is used when AI returns an empty or unusable selection.
     */
    public List<SourceSegment> selectFallbackSegments(
            Script script,
            List<SourceSegment> sourceSegments
    ) {

        if (sourceSegments == null || sourceSegments.isEmpty()) {
            return List.of();
        }

        Set<String> scriptKeywords =
                extractKeywords(script);

        List<SourceSegment> ranked =
                sourceSegments.stream()
                        .map(segment ->
                                new ScoredSegment(
                                        segment,
                                        calculateScore(
                                                segment,
                                                scriptKeywords
                                        )
                                )
                        )
                        .sorted(
                                Comparator.comparingDouble(
                                        ScoredSegment::score
                                ).reversed()
                        )
                        .limit(10)
                        .map(ScoredSegment::segment)
                        .sorted(
                                Comparator.comparing(
                                        SourceSegment::getSegmentIndex
                                )
                        )
                        .toList();

        /*
         * If keyword extraction produced no useful signal,
         * preserve the beginning of the source rather than
         * returning an empty selection.
         */
        if (ranked.isEmpty()) {
            return sourceSegments.stream()
                    .limit(10)
                    .sorted(
                            Comparator.comparing(
                                    SourceSegment::getSegmentIndex
                            )
                    )
                    .toList();
        }

        return ranked;
    }

    private double calculateScore(
            SourceSegment segment,
            Set<String> keywords
    ) {

        if (segment == null ||
                segment.getText() == null ||
                segment.getText().isBlank()) {
            return 0.0;
        }

        if (keywords.isEmpty()) {
            return 0.0;
        }

        String text =
                segment.getText()
                        .toLowerCase(Locale.ROOT);

        long matches =
                keywords.stream()
                        .filter(text::contains)
                        .count();

        return (double) matches / keywords.size();
    }

    private Set<String> extractKeywords(
            Script script
    ) {

        if (script == null) {
            return Set.of();
        }

        String text =
                String.join(
                        " ",
                        safe(script.getTitle()),
                        safe(script.getHook()),
                        safe(script.getBody()),
                        safe(script.getCallToAction())
                );

        return Arrays.stream(
                        text.toLowerCase(Locale.ROOT)
                                .replaceAll(
                                        "[^a-z0-9 ]",
                                        " "
                                )
                                .split("\\s+")
                )
                .filter(word -> word.length() >= 4)
                .filter(word -> !STOP_WORDS.contains(word))
                .collect(Collectors.toSet());
    }

    private String safe(String value) {
        return value == null ? "" : value;
    }

    private static final Set<String> STOP_WORDS =
            Set.of(
                    "this",
                    "that",
                    "with",
                    "from",
                    "they",
                    "them",
                    "have",
                    "will",
                    "your",
                    "about",
                    "what",
                    "when",
                    "where",
                    "which",
                    "would",
                    "could",
                    "should",
                    "there",
                    "their",
                    "these",
                    "those",
                    "into",
                    "than",
                    "then",
                    "because",
                    "just",
                    "very",
                    "some",
                    "more",
                    "also",
                    "only",
                    "been",
                    "were",
                    "does",
                    "don't",
                    "it's"
            );

    private record ScoredSegment(
            SourceSegment segment,
            double score
    ) {
    }
}