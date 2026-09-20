package com.yatharth.contentplatform.content.admin.dto;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;

import java.time.Instant;

public record AdminIdeaResponse(
        Long id,
        String title,
        String hook,
        String angle,
        String description,
        IdeaStatus status,
        Double originalityScore,
        Double audienceFitScore,
        Double transformationScore,
        Instant createdAt,
        Instant updatedAt
) {

    public static AdminIdeaResponse from(ContentIdea idea) {
        return new AdminIdeaResponse(
                idea.getId(),
                idea.getTitle(),
                idea.getHook(),
                idea.getAngle(),
                idea.getDescription(),
                idea.getStatus(),
                idea.getOriginalityScore(),
                idea.getAudienceFitScore(),
                idea.getTransformationScore(),
                idea.getCreatedAt(),
                idea.getUpdatedAt()
        );
    }
}