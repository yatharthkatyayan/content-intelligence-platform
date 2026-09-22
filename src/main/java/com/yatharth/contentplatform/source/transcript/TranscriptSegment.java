package com.yatharth.contentplatform.source.transcript;

public record TranscriptSegment(
        String text,
        Integer startTimeSeconds,
        Integer endTimeSeconds
) {
}