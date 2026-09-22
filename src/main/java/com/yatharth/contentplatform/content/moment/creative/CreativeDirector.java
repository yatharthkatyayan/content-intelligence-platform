package com.yatharth.contentplatform.content.moment.creative;

import com.yatharth.contentplatform.content.moment.script.StoryScript;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.util.List;

public interface CreativeDirector {

    CreativePlan direct(
            SourceContent sourceContent,
            List<SourceSegment> selectedSourceSegments,
            MomentStoryStrategy strategy,
            StoryScript script
    );
}