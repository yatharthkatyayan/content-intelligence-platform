package com.yatharth.contentplatform.source.anime.proxy;

import java.time.Instant;

public record AnalysisProxyRemoteAccessResponse(
        Long sourceContentId,
        AnalysisProxyRemoteArtifactStatus status,
        String objectKey,
        Long sizeBytes,
        String artifactFingerprint,
        String reviewUrl,
        Instant reviewUrlExpiresAt,
        Instant remoteExpiresAt,
        String lastError
) {}
