package com.yatharth.contentplatform.source.transcript;

import java.util.List;

public record TimedTranscriptSegment(
        Long sourceSegmentId,
        String text,
        Double startTimeSeconds,
        Double endTimeSeconds,
        List<TimedTranscriptWord> words
) {
}