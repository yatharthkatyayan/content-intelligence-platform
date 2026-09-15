package com.yatharth.contentplatform.content.lineage.dto;

import java.time.Instant;

public record DiscoveredContentResponse(

        SourceData source,

        CandidateData candidate
) {

    public record SourceData(
            Long id,
            Long sourceId,
            String externalId,
            String title,
            String description,
            String url,
            String thumbnailUrl,
            String authorName,
            Instant publishedAt,
            Integer durationSeconds,
            Long viewCount,
            Long likeCount,
            Long commentCount,
            Instant discoveredAt
    ) {}

    public record CandidateData(
            Long id,
            String status,
            Double viralityScore,
            Double audienceFitScore,
            Double freshnessScore,
            Double topicRelevanceScore,
            Double transformationPotentialScore,
            Double noveltyScore,
            Double riskPenalty,
            Double opportunityScore,
            Instant analyzedAt,
            Instant createdAt
    ) {}
}