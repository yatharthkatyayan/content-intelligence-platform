package com.yatharth.contentplatform.youtube.analytics;

import com.google.api.services.youtube.YouTube;
import com.google.api.services.youtube.model.Channel;
import com.google.api.services.youtube.model.PlaylistItem;
import com.yatharth.contentplatform.youtube.auth.YouTubeOAuthService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class YouTubeChannelCatalogService {

    private final YouTubeOAuthService youTubeOAuthService;

    public ChannelCatalog loadMine() {
        try {
            YouTube youtube =
                    youTubeOAuthService.getYouTubeClient();

            var channels =
                    youtube.channels()
                            .list(
                                    List.of(
                                            "snippet",
                                            "contentDetails"
                                    )
                            )
                            .setMine(true)
                            .execute();

            if (channels.getItems() == null
                    || channels.getItems().isEmpty()) {
                throw new IllegalStateException(
                        "YouTube OAuth succeeded but no owned channel was found"
                );
            }

            Channel channel =
                    channels.getItems().getFirst();

            String uploadsPlaylistId =
                    channel.getContentDetails()
                            .getRelatedPlaylists()
                            .getUploads();

            if (uploadsPlaylistId == null
                    || uploadsPlaylistId.isBlank()) {
                throw new IllegalStateException(
                        "Owned YouTube channel has no uploads playlist"
                );
            }

            List<YouTubeChannelVideo> videos =
                    loadUploads(
                            youtube,
                            channel.getId(),
                            uploadsPlaylistId
                    );

            return new ChannelCatalog(
                    channel.getId(),
                    channel.getSnippet() == null
                            ? null
                            : channel.getSnippet().getTitle(),
                    videos
            );
        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to read owned YouTube channel catalog",
                    exception
            );
        }
    }

    public Map<String, YouTubeRealtimeStatistics> loadRealtimeStatistics(
            List<YouTubeChannelVideo> videos
    ) {
        if (videos == null || videos.isEmpty()) {
            return Map.of();
        }

        try {
            YouTube youtube =
                    youTubeOAuthService.getYouTubeClient();

            Map<String, YouTubeRealtimeStatistics> statistics =
                    new LinkedHashMap<>();

            for (int start = 0;
                 start < videos.size();
                 start += 50) {
                int end = Math.min(start + 50, videos.size());

                List<String> ids =
                        videos.subList(start, end)
                                .stream()
                                .map(YouTubeChannelVideo::videoId)
                                .toList();

                var response =
                        youtube.videos()
                                .list(List.of("statistics"))
                                .setId(ids)
                                .execute();

                if (response.getItems() == null) {
                    continue;
                }

                for (var item : response.getItems()) {
                    var stats = item.getStatistics();

                    statistics.put(
                            item.getId(),
                            new YouTubeRealtimeStatistics(
                                    item.getId(),
                                    stats == null
                                            || stats.getViewCount() == null
                                            ? 0L
                                            : stats.getViewCount().longValue(),
                                    stats == null
                                            || stats.getLikeCount() == null
                                            ? 0L
                                            : stats.getLikeCount().longValue(),
                                    stats == null
                                            || stats.getCommentCount() == null
                                            ? 0L
                                            : stats.getCommentCount().longValue()
                            )
                    );
                }
            }

            return Map.copyOf(statistics);
        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to read near-real-time YouTube video statistics",
                    exception
            );
        }
    }

    private List<YouTubeChannelVideo> loadUploads(
            YouTube youtube,
            String channelId,
            String uploadsPlaylistId
    ) throws Exception {
        List<YouTubeChannelVideo> videos = new ArrayList<>();
        String pageToken = null;

        do {
            var request =
                    youtube.playlistItems()
                            .list(
                                    List.of(
                                            "snippet",
                                            "contentDetails"
                                    )
                            )
                            .setPlaylistId(uploadsPlaylistId)
                            .setMaxResults(50L);

            if (pageToken != null
                    && !pageToken.isBlank()) {
                request.setPageToken(pageToken);
            }

            var response = request.execute();

            if (response.getItems() != null) {
                for (PlaylistItem item : response.getItems()) {
                    String videoId =
                            item.getContentDetails() == null
                                    ? null
                                    : item.getContentDetails()
                                            .getVideoId();

                    if (videoId == null
                            || videoId.isBlank()) {
                        continue;
                    }

                    Instant publishedAt = null;

                    if (item.getContentDetails()
                                    .getVideoPublishedAt()
                            != null) {
                        publishedAt = Instant.ofEpochMilli(
                                item.getContentDetails()
                                        .getVideoPublishedAt()
                                        .getValue()
                        );
                    } else if (item.getSnippet() != null
                            && item.getSnippet().getPublishedAt()
                            != null) {
                        publishedAt = Instant.ofEpochMilli(
                                item.getSnippet()
                                        .getPublishedAt()
                                        .getValue()
                        );
                    }

                    String title =
                            item.getSnippet() == null
                                    || item.getSnippet().getTitle() == null
                                    ? videoId
                                    : item.getSnippet().getTitle();

                    videos.add(
                            new YouTubeChannelVideo(
                                    videoId,
                                    channelId,
                                    title,
                                    publishedAt
                            )
                    );
                }
            }

            pageToken = response.getNextPageToken();
        } while (pageToken != null && !pageToken.isBlank());

        return List.copyOf(videos);
    }

    public record ChannelCatalog(
            String channelId,
            String channelTitle,
            List<YouTubeChannelVideo> videos
    ) {
    }
}
