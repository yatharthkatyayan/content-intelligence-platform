package com.yatharth.contentplatform.content.admin.dto;

import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;

import java.time.Instant;

public record AdminVideoResponse(
        Long id,
        Long ideaId,
        String ideaTitle,
        String title,
        String filePath,
        Integer durationSeconds,
        VideoStatus status,
        Double qualityScore,
        Double riskScore,
        Instant createdAt,
        Instant updatedAt
) {

    public static AdminVideoResponse from(Video video) {
        return new AdminVideoResponse(
                video.getId(),
                video.getIdea().getId(),
                video.getIdea().getTitle(),
                video.getTitle(),
                video.getFilePath(),
                video.getDurationSeconds(),
                video.getStatus(),
                video.getQualityScore(),
                video.getRiskScore(),
                video.getCreatedAt(),
                video.getUpdatedAt()
        );
    }
}