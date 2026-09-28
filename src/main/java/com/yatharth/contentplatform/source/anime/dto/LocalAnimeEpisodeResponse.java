package com.yatharth.contentplatform.source.anime.dto;

import java.util.List;

public record LocalAnimeEpisodeResponse(
        Long sourceContentId,
        String sourceType,
        String title,
        String sourceUrl,
        boolean reusedExisting,
        double durationSeconds,
        int width,
        int height,
        String frameRate,
        Integer subtitleStreamIndex,
        String subtitleLanguage,
        String subtitleTitle,
        int transcriptSegmentCount,
        List<MediaTrack> tracks
) {
    public record MediaTrack(
            int index,
            String type,
            String codec,
            String language,
            String title
    ) {
    }
}
