package com.yatharth.contentplatform.content.video.media;

import java.util.List;

public record MediaWorkerRequest(
        String sourceUrl,
        List<MediaWorkerSegment> segments,
        String outputName
) {
}