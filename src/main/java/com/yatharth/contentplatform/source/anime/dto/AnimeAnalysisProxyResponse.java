package com.yatharth.contentplatform.source.anime.dto;

public record AnimeAnalysisProxyResponse(
        Long sourceContentId,
        String sourceTitle,
        String sourceFingerprint,
        String proxyConfigFingerprint,
        String proxyFileName,
        String proxyPath,
        double durationSeconds,
        int width,
        int height,
        long sizeBytes,
        boolean reusedExisting
) {
}

