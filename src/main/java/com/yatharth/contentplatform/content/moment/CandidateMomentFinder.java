package com.yatharth.contentplatform.content.moment;

import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.util.List;

public interface CandidateMomentFinder {

    CandidateMomentResult find(
            SourceContent sourceContent,
            List<SourceSegment> sourceSegments
    );
}