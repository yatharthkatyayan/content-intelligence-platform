package com.yatharth.contentplatform.source.transcript;

import java.util.List;

public record NormalizedTranscriptSegment(
        String text,
        Integer startTimeSeconds,
        Integer endTimeSeconds,
        List<TranscriptWord> words
) {
}