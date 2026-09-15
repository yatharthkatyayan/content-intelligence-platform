package com.yatharth.contentplatform.content.video.media;

public record MediaWorkerResponse(
        String filePath,
        int durationSeconds
) {
}