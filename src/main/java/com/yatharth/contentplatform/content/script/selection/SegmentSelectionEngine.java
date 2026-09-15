package com.yatharth.contentplatform.content.script.selection;

import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.util.List;

public interface SegmentSelectionEngine {

    SegmentSelectionResult select(
            Script script,
            List<SourceSegment> sourceSegments
    );
}