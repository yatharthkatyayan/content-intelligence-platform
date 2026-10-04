package com.yatharth.contentplatform.source.anime.transcript;

import java.util.List;

public record AnimeDubTranscriptImportRequest(
        String sourceFingerprint,
        String transcriptionConfigFingerprint,
        Double windowStartTimeSeconds,
        Double windowEndTimeSeconds,
        Integer audioStreamIndex,
        String language,
        String engine,
        String model,
        String text,
        List<Word> words
) {
    public record Word(
            int wordIndex,
            String text,
            double startTimeSeconds,
            double endTimeSeconds,
            Double confidence
    ) {
    }
}
