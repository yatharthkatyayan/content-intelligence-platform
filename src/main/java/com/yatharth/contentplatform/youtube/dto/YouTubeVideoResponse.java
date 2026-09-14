package com.yatharth.contentplatform.youtube.dto;

import java.util.List;

public record YouTubeVideoResponse(
        List<YouTubeVideoItem> items
) {
}