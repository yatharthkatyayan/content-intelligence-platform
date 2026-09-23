package com.yatharth.contentplatform.content.generation.visual;

import com.yatharth.contentplatform.content.generation.script.NarrationScript;
import com.yatharth.contentplatform.content.generation.story.StoryBrief;

public interface VisualBeatPlanner {

    VisualBeatPlan plan(
            StoryBrief storyBrief,
            NarrationScript narrationScript
    );
}