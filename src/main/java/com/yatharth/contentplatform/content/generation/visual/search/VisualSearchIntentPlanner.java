package com.yatharth.contentplatform.content.generation.visual.search;

import com.yatharth.contentplatform.content.generation.script.NarrationScript;
import com.yatharth.contentplatform.content.generation.story.StoryBrief;

public interface VisualSearchIntentPlanner {

    VisualSearchIntentPlan plan(
            StoryBrief storyBrief,
            NarrationScript narrationScript
    );
}