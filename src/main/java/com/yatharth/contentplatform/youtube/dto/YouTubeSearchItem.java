package com.yatharth.contentplatform.youtube.dto;

public record YouTubeSearchItem(
        Id id,
        Snippet snippet
) {

    public record Id(
            String videoId
    ) {
    }

    public record Snippet(
            String title,
            String description,
            String channelTitle,
            String publishedAt,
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
            String url,
            Integer width,
            Integer height
    ) {
    }
}