package com.yatharth.contentplatform.source.dto;

import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.time.Instant;

public record SourceSegmentResponse(
        Long id,
        Long sourceContentId,
        Integer segmentIndex,
        Integer startTimeSeconds,
        Integer endTimeSeconds,
        String text,
        Instant createdAt
) {

    public static SourceSegmentResponse from(SourceSegment segment) {
        return new SourceSegmentResponse(
                segment.getId(),
                segment.getSourceContent().getId(),
                segment.getSegmentIndex(),
                segment.getStartTimeSeconds(),
                segment.getEndTimeSeconds(),
                segment.getText(),
                segment.getCreatedAt()
        );
    }
}