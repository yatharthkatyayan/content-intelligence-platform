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

        if (sourceSegments.size() <= MAX_SEGMENTS_FOR_AI) {
            return sourceSegments;
        }

        Set<String> scriptKeywords =
                extractKeywords(script);

        return sourceSegments.stream()
                .map(segment -> new ScoredSegment(
                        segment,
                        calculateScore(
                                segment,
                                scriptKeywords
                        )
                ))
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

    private double calculateScore(
            SourceSegment segment,
            Set<String> keywords
    ) {

        String text =
                segment.getText()
                        .toLowerCase(Locale.ROOT);

        if (keywords.isEmpty()) {
            return 0;
        }

        long matches =
                keywords.stream()
                        .filter(text::contains)
                        .count();

        return (double) matches / keywords.size();
    }

    private Set<String> extractKeywords(
            Script script
    ) {

        String text = String.join(
                " ",
                script.getTitle(),
                script.getHook(),
                script.getBody(),
                script.getCallToAction()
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