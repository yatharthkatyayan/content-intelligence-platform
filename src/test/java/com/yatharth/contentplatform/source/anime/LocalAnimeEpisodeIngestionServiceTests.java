package com.yatharth.contentplatform.source.anime;

import com.yatharth.contentplatform.source.anime.dto.IngestLocalAnimeEpisodeRequest;
import com.yatharth.contentplatform.source.anime.dto.LocalAnimeEpisodeResponse;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class LocalAnimeEpisodeIngestionServiceTests {

    @Test
    void ingestsMetadataWithoutCallingSubtitleEndpointWhenFileHasNoSubtitleTrack() {
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);
        LocalAnimeEpisodePersistenceService persistenceService =
                mock(LocalAnimeEpisodePersistenceService.class);

        IngestLocalAnimeEpisodeRequest request = new IngestLocalAnimeEpisodeRequest(
                "Jujutsu Kaisen",
                "Season 2 Episode 1",
                1,
                "jjk-s02e01.mkv",
                null
        );

        when(mediaClient.inspect("jjk-s02e01.mkv"))
                .thenReturn(new LocalAnimeMediaClient.Inspection(
                        "jjk-s02e01.mkv",
                        1435.0,
                        1920,
                        1080,
                        "24000/1001",
                        "source-fingerprint",
                        "config-fingerprint",
                        List.of(
                                new LocalAnimeMediaClient.Track(0, "video", "h264", null, null),
                                new LocalAnimeMediaClient.Track(1, "audio", "aac", "eng", "English Dub")
                        )
                ));

        when(persistenceService.persist(eq(request), any(), any(), eq(null)))
                .thenReturn(new LocalAnimeEpisodePersistenceService.PersistedEpisode(
                        91L,
                        "Jujutsu Kaisen - Episode 1 - Season 2 Episode 1",
                        false,
                        0
                ));

        LocalAnimeEpisodeResponse response =
                new LocalAnimeEpisodeIngestionService(
                        mediaClient,
                        persistenceService
                ).ingest(request);

        assertThat(response.sourceContentId()).isEqualTo(91L);
        assertThat(response.subtitleStreamIndex()).isNull();
        assertThat(response.transcriptSegmentCount()).isZero();
        verify(mediaClient, never()).transcript(any(), any());
    }
}
