package com.yatharth.contentplatform.content.moment.render;

/**
 * One source-dialogue token aligned to the original media timeline.
 *
 * verified=true means the lexical text has already passed the external GPT
 * caption-verification gate and must not be heuristically rewritten/deduplicated
 * downstream. WhisperX remains authoritative for start/end timing.
 */
public record SourceDialogueWord(
        int wordIndex,
        String text,
        double startTimeSeconds,
        double endTimeSeconds,
        Double confidence,
        Boolean verified
) {
    public SourceDialogueWord(
            int wordIndex,
            String text,
            double startTimeSeconds,
            double endTimeSeconds,
            Double confidence
    ) {
        this(
                wordIndex,
                text,
                startTimeSeconds,
                endTimeSeconds,
                confidence,
                false
        );
    }
}
