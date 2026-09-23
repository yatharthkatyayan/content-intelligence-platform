package com.yatharth.contentplatform.content.generation.script;

import com.yatharth.contentplatform.content.generation.story.StoryBrief;

public interface StoryNarrationGenerator {

    NarrationScript generate(
            StoryBrief storyBrief
    );
}