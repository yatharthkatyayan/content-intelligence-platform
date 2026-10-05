package com.yatharth.contentplatform.source.anime.transcript;

public record AnimeDubTranscriptPreprocessResponse(
        Long sourceContentId,
        String status,
        String sourceFingerprint,
        String configFingerprint,
        double episodeDurationSeconds,
        double chunkSeconds,
        double overlapSeconds,
        int totalChunks,
        double coverageStartTimeSeconds,
        double coverageEndTimeSeconds,
        int wordCount,
        String language,
        String engine,
        String modelName,
        double elapsedSeconds
) {
}