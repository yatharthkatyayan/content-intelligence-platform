package com.yatharth.contentplatform.source.anime;

import java.util.List;

public record AnimeEpisodeContext(
        boolean animeSource,
        String animeName,
        String episodeLabel,
        String canonicalTitle,
        String synopsis,
        List<String> genres
) {

    public static AnimeEpisodeContext notAnime() {
        return new AnimeEpisodeContext(false, null, null, null, null, List.of());
    }

    public String asPromptSection() {
        if (!animeSource) {
            return "";
        }

        return """

                ================================
                ANIME EPISODE CONTEXT
                ================================

                Anime: %s
                Episode: %s
                Canonical title: %s
                Genre: %s
                Reference synopsis: %s

                This context is background only. The supplied episode
                dialogue remains the authority for what happens in this
                Short. Use the context to identify characters, stakes, and
                terminology; do not invent plot events from it.
                """.formatted(
                valueOrUnknown(animeName),
                valueOrUnknown(episodeLabel),
                valueOrUnknown(canonicalTitle),
                genres == null || genres.isEmpty() ? "unknown" : String.join(", ", genres),
                valueOrUnknown(synopsis)
        );
    }

    private String valueOrUnknown(String value) {
        return value == null || value.isBlank() ? "unknown" : value;
    }
}
