package com.yatharth.contentplatform.content.admin.anime.dto;

import java.time.Instant;

public record AdminAnimeVideoAnalysisResponse(
        Long id,
        String analysisVersion,
        Double episodeDurationSeconds,
        Integer chunkSeconds,
        Integer editCount,
        Instant createdAt,
        Instant updatedAt
) {
}
