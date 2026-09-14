package com.yatharth.contentplatform.youtube.dto;

public record YouTubeVideoItem(
        String id,
        Statistics statistics,
        ContentDetails contentDetails
) {

    public record Statistics(
            Long viewCount,
            Long likeCount,
            Long commentCount
    ) {
    }

    public record ContentDetails(
            String duration
    ) {
    }
}