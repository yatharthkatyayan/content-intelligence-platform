package com.yatharth.contentplatform.source.anime.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.PositiveOrZero;
import jakarta.validation.constraints.Size;

public record IngestLocalAnimeEpisodeRequest(
        @NotBlank @Size(max = 400) String animeName,
        @NotBlank @Size(max = 400) String episodeName,
        @Positive Integer episodeNumber,
        @NotBlank @Size(max = 500) String relativePath,
        @PositiveOrZero Integer subtitleStreamIndex
) {
}
