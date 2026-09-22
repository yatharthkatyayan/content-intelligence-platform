package com.yatharth.contentplatform.content.moment.script;

import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.util.List;

public interface StoryScriptWriter {

    StoryScript write(
            SourceContent sourceContent,
            List<SourceSegment> selectedSourceSegments,
            MomentStoryStrategy strategy
    );
}