package com.yatharth.contentplatform.source.transcript;

public record NormalizedTranscriptSegment(
        String text,
        Integer startTimeSeconds,
        Integer endTimeSeconds
) {}