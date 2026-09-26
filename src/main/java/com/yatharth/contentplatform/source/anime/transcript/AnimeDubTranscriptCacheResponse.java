package com.yatharth.contentplatform.source.anime.transcript;

public record AnimeDubTranscriptCacheResponse(
        Long sourceContentId,
        String sourceFingerprint,
        String configFingerprint,
        Double windowStartTimeSeconds,
        Double windowEndTimeSeconds,
        Integer audioStreamIndex,
        String language,
        String engine,
        String modelName,
        int wordCount
) {
}
