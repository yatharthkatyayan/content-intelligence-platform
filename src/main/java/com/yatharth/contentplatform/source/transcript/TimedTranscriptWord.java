package com.yatharth.contentplatform.source.transcript;

public record TimedTranscriptWord(
        Integer index,
        String text,
        Double startTimeSeconds,
        Double endTimeSeconds
) {
}