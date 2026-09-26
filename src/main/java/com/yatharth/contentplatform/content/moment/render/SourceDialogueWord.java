package com.yatharth.contentplatform.content.moment.render;

public record SourceDialogueWord(
        int wordIndex,
        String text,
        double startTimeSeconds,
        double endTimeSeconds,
        Double confidence
) {
}
