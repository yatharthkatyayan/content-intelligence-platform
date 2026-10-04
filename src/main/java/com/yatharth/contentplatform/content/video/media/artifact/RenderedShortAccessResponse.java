package com.yatharth.contentplatform.content.video.media.artifact;

import java.time.Instant;

public record RenderedShortAccessResponse(
        Long mediaJobId,
        RenderedShortArtifactStatus status,
        String provider,
        String objectKey,
        Long sizeBytes,
        String artifactFingerprint,
        String reviewUrl,
        Instant reviewUrlExpiresAt,
        String error
) {
}
