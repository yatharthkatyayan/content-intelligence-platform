package com.yatharth.contentplatform.content.video.media.artifact;

public record RenderedShortUploadResult(
        String objectKey,
        String bucket,
        long sizeBytes,
        String artifactFingerprint,
        long bucketUsageBytesAfterUpload,
        boolean storageWarning
) {
}
