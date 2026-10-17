package com.yatharth.contentplatform.content.anime.recap;

import java.util.List;

/** Explicitly returns an editorial blueprint, not a rendered/rights-cleared Short. */
public record EpisodeRecapSeriesResponse(
        Long seriesId,
        Long sourceContentId,
        String sourceFingerprint,
        String seriesRevision,
        String status,
        int totalParts,
        List<String> requiredBeatIds,
        List<Part> parts
) {
    public record Part(
            Long partId,
            int partNumber,
            double sourceStartSeconds,
            double sourceEndSeconds,
            int targetDurationSeconds,
            String title,
            String narrationOutline,
            String endingHook,
            List<String> beatIds,
            String status,
            String outroNarration,
            String outroCaptionText,
            boolean nextPartConfirmedLive
    ) {}
}
