package com.yatharth.contentplatform.content.video.media;

import java.util.List;

public record MediaAssemblyRequest(
        String sourceUrl,
        List<MediaWorkerSegment> segments,
        Long scriptId
) {
}