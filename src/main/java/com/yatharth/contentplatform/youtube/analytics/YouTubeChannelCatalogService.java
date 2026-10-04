package com.yatharth.contentplatform.youtube.analytics;

import com.google.api.services.youtube.YouTube;
import com.google.api.services.youtube.model.Channel;
import com.google.api.services.youtube.model.PlaylistItem;
import com.yatharth.contentplatform.youtube.auth.YouTubeOAuthService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;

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
