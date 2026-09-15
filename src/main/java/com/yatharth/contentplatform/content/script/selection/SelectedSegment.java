package com.yatharth.contentplatform.content.script.selection;

public record SelectedSegment(
        Long sourceSegmentId,
        Integer selectionOrder,
        Double relevanceScore
) {
}