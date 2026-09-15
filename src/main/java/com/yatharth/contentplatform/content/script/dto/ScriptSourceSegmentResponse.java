package com.yatharth.contentplatform.content.script.dto;

import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;

import java.time.Instant;

public record ScriptSourceSegmentResponse(
        Long id,
        Long scriptId,
        Long sourceSegmentId,
        Integer selectionOrder,
        Double relevanceScore,
        Integer startTimeSeconds,
        Integer endTimeSeconds,
        String text,
        Instant createdAt
) {

    public static ScriptSourceSegmentResponse from(
            ScriptSourceSegment selection
    ) {
        return new ScriptSourceSegmentResponse(
                selection.getId(),
                selection.getScript().getId(),
                selection.getSourceSegment().getId(),
                selection.getSelectionOrder(),
                selection.getRelevanceScore(),
                selection.getSourceSegment().getStartTimeSeconds(),
                selection.getSourceSegment().getEndTimeSeconds(),
                selection.getSourceSegment().getText(),
                selection.getCreatedAt()
        );
    }
}