package com.yatharth.contentplatform.content.dto;

import com.yatharth.contentplatform.content.entity.CandidateStatus;
import com.yatharth.contentplatform.content.entity.ContentCandidate;

import java.time.Instant;

public record CandidateResponse(
        Long id,
        Long sourceContentId,
        CandidateStatus status,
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
) {

    public static CandidateResponse from(ContentCandidate candidate) {
        return new CandidateResponse(
                candidate.getId(),
                candidate.getSourceContent().getId(),
                candidate.getStatus(),
                candidate.getViralityScore(),
                candidate.getAudienceFitScore(),
                candidate.getFreshnessScore(),
                candidate.getTopicRelevanceScore(),
                candidate.getTransformationPotentialScore(),
                candidate.getNoveltyScore(),
                candidate.getRiskPenalty(),
                candidate.getOpportunityScore(),
                candidate.getAnalyzedAt(),
                candidate.getCreatedAt()
        );
    }
}