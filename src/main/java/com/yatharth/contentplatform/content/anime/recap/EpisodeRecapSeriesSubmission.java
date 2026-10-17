package com.yatharth.contentplatform.content.anime.recap;

import java.util.List;

/** Editorial series blueprint; source navigation ranges are not executable media cuts. */
public record EpisodeRecapSeriesSubmission(
        String sourceFingerprint,
        String seriesRevision,
        List<String> requiredBeatIds,
        List<Part> parts
) {
    public record Part(
            Integer partNumber,
            Double sourceStartSeconds,
            Double sourceEndSeconds,
            Integer targetDurationSeconds,
            String title,
            String narrationOutline,
            String endingHook,
            List<String> beatIds
    ) {}
}
