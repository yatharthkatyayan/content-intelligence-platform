package com.yatharth.contentplatform.content.generation.story;

import java.util.List;

public record StoryBrief(
        StoryInputMode inputMode,
        String title,
        String topic,
        String goal,
        String audience,
        Integer targetDurationSeconds,
        String script,
        List<StoryFact> facts,
        List<ProvidedImageAsset> images
) {
}