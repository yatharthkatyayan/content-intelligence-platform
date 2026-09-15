package com.yatharth.contentplatform.content.video.media;

import java.nio.file.Path;

public record DownloadedMedia(
        Path filePath,
        int durationSeconds
) {
}