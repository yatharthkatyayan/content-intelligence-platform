package com.yatharth.contentplatform.content.idea.dto;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;

import java.time.Instant;

public record IdeaResponse(
        Long id,
        Long candidateId,
        String title,
        String hook,
        String angle,
        String description,
        IdeaStatus status,
        Double originalityScore,
        Double audienceFitScore,
        Double transformationScore,
        Instant createdAt
) {

    public static IdeaResponse from(ContentIdea idea) {
        return new IdeaResponse(
                idea.getId(),
                idea.getCandidate().getId(),
                idea.getTitle(),
                idea.getHook(),
                idea.getAngle(),
                idea.getDescription(),
                idea.getStatus(),
                idea.getOriginalityScore(),
                idea.getAudienceFitScore(),
                idea.getTransformationScore(),
                idea.getCreatedAt()
        );
    }
}