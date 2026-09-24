package com.yatharth.contentplatform.content.moment.strategy;

import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.util.List;

public interface MomentStoryStrategist {

    MomentStoryStrategy strategize(
            SourceContent sourceContent,
            List<SourceSegment> sourceSegments,
            List<CandidateMoment> candidates
    );

    default MomentStoryStrategy strategize(
            SourceContent sourceContent,
            List<SourceSegment> sourceSegments,
            List<CandidateMoment> candidates,
            String contentMode
    ) {
        return strategize(sourceContent, sourceSegments, candidates);
    }
}
