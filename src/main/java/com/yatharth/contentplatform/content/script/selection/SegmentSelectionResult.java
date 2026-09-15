package com.yatharth.contentplatform.content.script.selection;

import java.util.List;

public record SegmentSelectionResult(
        List<SelectedSegment> segments
) {
}