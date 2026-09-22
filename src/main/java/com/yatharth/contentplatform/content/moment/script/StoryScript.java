package com.yatharth.contentplatform.content.moment.script;

import java.util.List;

public record StoryScript(
        String title,
        String hook,
        List<String> narrationBlocks,
        String endingQuestion,
        Integer estimatedDurationSeconds
) {
}