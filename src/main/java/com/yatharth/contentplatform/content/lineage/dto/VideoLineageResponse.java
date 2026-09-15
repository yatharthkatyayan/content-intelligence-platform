package com.yatharth.contentplatform.content.lineage.dto;

import java.time.Instant;
import java.util.List;

public record VideoLineageResponse(

        VideoData video,

        SourceData source,

        CandidateData candidate,

        List<IdeaData> ideas,

        IdeaData selectedIdea,

        ScriptData script,

        List<SourceSegmentData> sourceSegments,

        List<SelectedSegmentData> selectedSegments,

        ProductionData production
) {

    public record VideoData(
            Long id,
            String title,
            String filePath,
            Integer durationSeconds,
            String status,
            Double qualityScore,
            Double riskScore,
            Instant createdAt,
            Instant updatedAt
    ) {}

    public record SourceData(
            Long id,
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

    public record IdeaData(
            Long id,
            String title,
            String hook,
            String angle,
            String description,
            String status,
            Double originalityScore,
            Double audienceFitScore,
            Double transformationScore,
            Instant createdAt,
            Instant updatedAt
    ) {}

    public record ScriptData(
            Long id,
            String title,
            String hook,
            String body,
            String callToAction,
            Integer estimatedDurationSeconds,
            String status,
            Instant createdAt,
            Instant updatedAt
    ) {}

    public record SourceSegmentData(
            Long id,
            Integer segmentIndex,
            Integer startTimeSeconds,
            Integer endTimeSeconds,
            String text,
            Instant createdAt
    ) {}

    public record SelectedSegmentData(
            Long id,
            Long sourceSegmentId,
            Integer selectionOrder,
            Double relevanceScore,
            Instant createdAt
    ) {}

    public record ProductionData(
            Long id,
            String status,
            String currentStage,
            String errorMessage,
            Integer retryCount,
            Instant startedAt,
            Instant completedAt,
            Instant createdAt,
            Instant updatedAt
    ) {}
}