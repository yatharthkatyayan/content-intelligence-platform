package com.yatharth.contentplatform.youtube.dto;

public record YouTubeVideoItem(
        String id,
        Snippet snippet,
        Statistics statistics,
        ContentDetails contentDetails
) {

    public record Snippet(
            String title,
            String description,
            String publishedAt,
            String channelTitle,
            Thumbnails thumbnails
    ) {
    }

    public record Thumbnails(
            Thumbnail defaultThumbnail,
            Thumbnail medium,
            Thumbnail high
    ) {
    }

    public record Thumbnail(
            String url
    ) {
    }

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