package com.yatharth.contentplatform.discovery.source;

import com.yatharth.contentplatform.discovery.ContentSource;
import com.yatharth.contentplatform.discovery.DiscoveredContent;
import com.yatharth.contentplatform.discovery.DiscoveryContext;
import com.yatharth.contentplatform.source.entity.SourceType;
import com.yatharth.contentplatform.youtube.dto.YouTubeSearchItem;
import com.yatharth.contentplatform.youtube.dto.YouTubeSearchResponse;
import com.yatharth.contentplatform.youtube.dto.YouTubeVideoItem;
import com.yatharth.contentplatform.youtube.dto.YouTubeVideoResponse;
import com.yatharth.contentplatform.youtube.util.YouTubeDurationParser;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

import java.net.URI;
import java.time.Instant;
import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

@Component
public class YouTubeContentSource implements ContentSource {

    private final RestClient restClient;
    private final String apiKey;

    public YouTubeContentSource(
            RestClient youtubeRestClient,
            @Value("${youtube.api.key}") String apiKey
    ) {
        this.restClient = youtubeRestClient;
        this.apiKey = apiKey;
    }

    @Override
    public SourceType getSourceType() {
        return SourceType.YOUTUBE;
    }

    @Override
    public List<DiscoveredContent> discover(
            DiscoveryContext context
    ) {

        List<YouTubeSearchItem> collectedItems = new ArrayList<>();

        String nextPageToken = null;

        while (collectedItems.size() < context.limit()) {

            int remaining = context.limit() - collectedItems.size();

            String currentPageToken = nextPageToken;

            YouTubeSearchResponse searchResponse =
                    restClient.get()
                            .uri(uriBuilder -> {

                                var builder = uriBuilder
                                        .path("/search")
                                        .queryParam("part", "snippet")
                                        .queryParam("q", context.niche())
                                        .queryParam("type", "video")
                                        .queryParam("order", "viewCount")
                                        .queryParam(
                                                "publishedAfter",
                                                context.publishedAfter().toString()
                                        )
                                        .queryParam(
                                                "relevanceLanguage",
                                                context.language()
                                        )
                                        .queryParam(
                                                "regionCode",
                                                context.targetCountries()
                                                        .iterator()
                                                        .next()
                                        )
                                        .queryParam(
                                                "maxResults",
                                                Math.min(remaining, 50)
                                        )
                                        .queryParam("key", apiKey);

                                if (currentPageToken != null) {
                                    builder.queryParam(
                                            "pageToken",
                                            currentPageToken
                                    );
                                }

                                return builder.build();
                            })
                            .retrieve()
                            .body(YouTubeSearchResponse.class);

            if (searchResponse == null ||
                    searchResponse.items() == null ||
                    searchResponse.items().isEmpty()) {
                break;
            }

            Set<String> collectedVideoIds =
                    collectedItems.stream()
                            .map(item -> item.id().videoId())
                            .collect(Collectors.toSet());

            for (YouTubeSearchItem item : searchResponse.items()) {

                String videoId = item.id().videoId();

                if (context.existingExternalIds().contains(videoId)) {
                    continue;
                }

                if (!collectedVideoIds.add(videoId)) {
                    continue;
                }

                collectedItems.add(item);

                if (collectedItems.size() >= context.limit()) {
                    break;
                }
            }

            nextPageToken = searchResponse.nextPageToken();

            if (nextPageToken == null ||
                    nextPageToken.isBlank()) {
                break;
            }
        }

        if (collectedItems.isEmpty()) {
            return Collections.emptyList();
        }

        List<YouTubeSearchItem> itemsToProcess =
                collectedItems.stream()
                        .limit(context.limit())
                        .toList();

        List<String> videoIds =
                itemsToProcess.stream()
                        .map(item -> item.id().videoId())
                        .toList();

        YouTubeVideoResponse videoResponse =
                restClient.get()
                        .uri(uriBuilder -> uriBuilder
                                .path("/videos")
                                .queryParam(
                                        "part",
                                        "statistics,contentDetails"
                                )
                                .queryParam(
                                        "id",
                                        String.join(",", videoIds)
                                )
                                .queryParam("key", apiKey)
                                .build())
                        .retrieve()
                        .body(YouTubeVideoResponse.class);

        Map<String, YouTubeVideoItem> videoDetails =
                videoResponse == null ||
                        videoResponse.items() == null
                        ? Collections.emptyMap()
                        : videoResponse.items()
                        .stream()
                        .collect(Collectors.toMap(
                                YouTubeVideoItem::id,
                                Function.identity()
                        ));

        return itemsToProcess
                .stream()
                .map(item -> mapToDiscoveredContent(
                        item,
                        videoDetails.get(item.id().videoId())
                ))
                .toList();
    }

    /**
     * Fetch metadata for one specific YouTube video.
     *
     * This is used when an operator wants to ingest an exact
     * YouTube video instead of relying on search discovery.
     */
    public DiscoveredContent discoverByUrl(String url) {

        String videoId = extractVideoId(url);

        YouTubeVideoResponse videoResponse =
                restClient.get()
                        .uri(uriBuilder -> uriBuilder
                                .path("/videos")
                                .queryParam(
                                        "part",
                                        "snippet,statistics,contentDetails"
                                )
                                .queryParam("id", videoId)
                                .queryParam("key", apiKey)
                                .build())
                        .retrieve()
                        .body(YouTubeVideoResponse.class);

        if (videoResponse == null ||
                videoResponse.items() == null ||
                videoResponse.items().isEmpty()) {

            throw new IllegalArgumentException(
                    "YouTube video was not found or is not publicly accessible: "
                            + videoId
            );
        }

        YouTubeVideoItem video =
                videoResponse.items().getFirst();

        if (video.snippet() == null) {
            throw new IllegalArgumentException(
                    "YouTube video metadata is unavailable: "
                            + videoId
            );
        }

        return mapVideoToDiscoveredContent(video);
    }

    private DiscoveredContent mapVideoToDiscoveredContent(
            YouTubeVideoItem video
    ) {
        YouTubeVideoItem.Snippet snippet =
                video.snippet();

        Long viewCount = null;
        Long likeCount = null;
        Long commentCount = null;

        if (video.statistics() != null) {
            viewCount = video.statistics().viewCount();
            likeCount = video.statistics().likeCount();
            commentCount = video.statistics().commentCount();
        }

        String thumbnailUrl =
                getThumbnailUrl(snippet);

        return new DiscoveredContent(
                video.id(),
                snippet.title(),
                snippet.description(),
                "https://www.youtube.com/watch?v="
                        + video.id(),
                thumbnailUrl,
                snippet.channelTitle(),
                Instant.parse(snippet.publishedAt()),
                video.contentDetails() != null
                        ? YouTubeDurationParser.parse(
                        video.contentDetails().duration()
                )
                        : null,
                viewCount,
                likeCount,
                commentCount
        );
    }

    private DiscoveredContent mapToDiscoveredContent(
            YouTubeSearchItem item,
            YouTubeVideoItem video
    ) {
        YouTubeSearchItem.Snippet snippet = item.snippet();

        Long viewCount = null;
        Long likeCount = null;
        Long commentCount = null;

        if (video != null && video.statistics() != null) {
            viewCount = video.statistics().viewCount();
            likeCount = video.statistics().likeCount();
            commentCount = video.statistics().commentCount();
        }

        return new DiscoveredContent(
                item.id().videoId(),
                snippet.title(),
                snippet.description(),
                "https://www.youtube.com/watch?v="
                        + item.id().videoId(),
                getThumbnailUrl(snippet),
                snippet.channelTitle(),
                Instant.parse(snippet.publishedAt()),
                video != null && video.contentDetails() != null
                        ? YouTubeDurationParser.parse(
                        video.contentDetails().duration()
                )
                        : null,
                viewCount,
                likeCount,
                commentCount
        );
    }

    private String getThumbnailUrl(
            YouTubeVideoItem.Snippet snippet
    ) {
        if (snippet.thumbnails() == null) {
            return null;
        }

        if (snippet.thumbnails().high() != null) {
            return snippet.thumbnails().high().url();
        }

        if (snippet.thumbnails().medium() != null) {
            return snippet.thumbnails().medium().url();
        }

        if (snippet.thumbnails().defaultThumbnail() != null) {
            return snippet.thumbnails().defaultThumbnail().url();
        }

        return null;
    }

    private String getThumbnailUrl(
            YouTubeSearchItem.Snippet snippet
    ) {
        if (snippet.thumbnails() == null) {
            return null;
        }

        if (snippet.thumbnails().high() != null) {
            return snippet.thumbnails().high().url();
        }

        if (snippet.thumbnails().medium() != null) {
            return snippet.thumbnails().medium().url();
        }

        if (snippet.thumbnails().defaultThumbnail() != null) {
            return snippet.thumbnails().defaultThumbnail().url();
        }

        return null;
    }

    private String extractVideoId(String url) {

        try {
            URI uri = URI.create(url);

            String host =
                    uri.getHost() == null
                            ? ""
                            : uri.getHost().toLowerCase();

            if (host.equals("youtube.com") ||
                    host.equals("www.youtube.com")) {

                String query = uri.getQuery();

                if (query != null) {
                    for (String parameter : query.split("&")) {

                        String[] parts =
                                parameter.split("=", 2);

                        if (parts.length == 2 &&
                                parts[0].equals("v") &&
                                !parts[1].isBlank()) {

                            return parts[1];
                        }
                    }
                }
            }

            if (host.equals("youtu.be") ||
                    host.equals("www.youtu.be")) {

                String path =
                        uri.getPath();

                if (path != null &&
                        path.length() > 1) {

                    return path.substring(1);
                }
            }

        } catch (Exception ignored) {
            // Convert invalid URLs into a consistent validation error below.
        }

        throw new IllegalArgumentException(
                "Invalid YouTube URL. Supported formats are "
                        + "https://www.youtube.com/watch?v=VIDEO_ID "
                        + "and https://youtu.be/VIDEO_ID"
        );
    }
}