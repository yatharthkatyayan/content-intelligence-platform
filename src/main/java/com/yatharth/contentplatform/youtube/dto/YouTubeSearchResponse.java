package com.yatharth.contentplatform.youtube.dto;

import java.util.List;

public record YouTubeSearchResponse(
        String nextPageToken,
        List<YouTubeSearchItem> items
) {
}