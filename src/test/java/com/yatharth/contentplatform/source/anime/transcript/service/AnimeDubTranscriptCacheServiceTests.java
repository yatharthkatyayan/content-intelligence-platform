package com.yatharth.contentplatform.source.anime.transcript.service;

import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.transcript.AnimeDubTranscriptImportRequest;
import com.yatharth.contentplatform.source.entity.SourceContent;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.anyDouble;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeDubTranscriptCacheServiceTests {

    @Test
    void expandsPlaySourceBySixSecondsAndMergesOverlappingWindows() {
        AnimeDubTranscriptCacheService service = service();

        List<AnimeDubTranscriptCacheService.TimeWindow> windows =
                service.bufferedPlaySourceWindows(
                        List.of(
                                scene(
                                        0,
                                        "PLAY_SOURCE",
                                        100.0,
                                        110.0
                                ),
                                scene(
                                        1,
                                        "NARRATION_OVER_SOURCE",
                                        110.0,
                                        114.0
                                ),
                                scene(
                                        2,
                                        "PLAY_SOURCE",
                                        118.0,
                                        125.0
                                ),
                                scene(
                                        3,
                                        "PLAY_SOURCE",
                                        200.0,
                                        210.0
                                )
                        ),
                        220.0
                );

        assertThat(windows)
                .extracting(
                        AnimeDubTranscriptCacheService.TimeWindow
                                ::startTimeSeconds,
                        AnimeDubTranscriptCacheService.TimeWindow
                                ::endTimeSeconds
                )
                .containsExactly(
                        org.assertj.core.groups.Tuple.tuple(
                                94.0,
                                131.0
                        ),
                        org.assertj.core.groups.Tuple.tuple(
                                194.0,
                                216.0
                        )
                );
    }

    @Test
    void clampsContextWindowToEpisodeBounds() {
        AnimeDubTranscriptCacheService service =
                service();

        List<AnimeDubTranscriptCacheService.TimeWindow> windows =
                service.bufferedPlaySourceWindows(
                        List.of(
                                scene(
                                        0,
                                        "PLAY_SOURCE",
                                        2.0,
                                        8.0
                                ),
                                scene(
                                        1,
                                        "PLAY_SOURCE",
                                        95.0,
                                        99.0
                                )
                        ),
                        100.0
                );

        assertThat(windows)
                .extracting(
                        AnimeDubTranscriptCacheService.TimeWindow
                                ::startTimeSeconds,
                        AnimeDubTranscriptCacheService.TimeWindow
                                ::endTimeSeconds
                )
                .containsExactly(
                        org.assertj.core.groups.Tuple.tuple(
                                0.0,
                                14.0
                        ),
                        org.assertj.core.groups.Tuple.tuple(
                                89.0,
                                100.0
                        )
                );
    }

    @Test
    void preprocessWindowsCoverWholeEpisodeWithOverlap() {
        AnimeDubTranscriptCacheService service =
                service();

        List<AnimeDubTranscriptCacheService.TimeWindow> windows =
                service.preprocessWindows(
                        130.0,
                        60.0,
                        6.0
                );

        assertThat(windows)
                .extracting(
                        AnimeDubTranscriptCacheService.TimeWindow
                                ::startTimeSeconds,
                        AnimeDubTranscriptCacheService.TimeWindow
                                ::endTimeSeconds
                )
                .containsExactly(
                        org.assertj.core.groups.Tuple.tuple(
                                0.0,
                                60.0
                        ),
                        org.assertj.core.groups.Tuple.tuple(
                                54.0,
                                114.0
                        ),
                        org.assertj.core.groups.Tuple.tuple(
                                108.0,
                                130.0
                        )
                );
    }

    @Test
    void importsGpuFullEpisodeAgainstAuthoritativeLocalFingerprint() {
        LocalAnimeMediaClient mediaClient =
                mock(LocalAnimeMediaClient.class);
        AnimeDubTranscriptPersistenceService persistence =
                mock(AnimeDubTranscriptPersistenceService.class);
        AnimeDubTranscriptCacheService service =
                new AnimeDubTranscriptCacheService(
                        mediaClient,
                        persistence
                );

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(89L);
        sourceContent.setUrl(
                "local-media:///JJK%20S02E05.mkv"
        );

        when(mediaClient.inspect("JJK S02E05.mkv"))
                .thenReturn(
                        new LocalAnimeMediaClient.Inspection(
                                "JJK S02E05.mkv",
                                1435.0,
                                1920,
                                1080,
                                "24000/1001",
                                "local-source-fingerprint",
                                "local-runtime-config",
                                List.of()
                        )
                );

        AnimeDubTranscriptSnapshot expected =
                new AnimeDubTranscriptSnapshot(
                        89L,
                        "local-source-fingerprint",
                        "gpu-large-v3-config",
                        null,
                        null,
                        1,
                        "en",
                        "WHISPER_X",
                        "large-v3",
                        "hello",
                        List.of()
                );

        when(persistence.saveFullEpisode(
                org.mockito.ArgumentMatchers.eq(89L),
                org.mockito.ArgumentMatchers.any(
                        LocalAnimeMediaClient.DubTranscript.class
                )
        )).thenReturn(expected);

        AnimeDubTranscriptImportRequest request =
                new AnimeDubTranscriptImportRequest(
                        "local-source-fingerprint",
                        "gpu-large-v3-config",
                        null,
                        null,
                        1,
                        "en",
                        "WHISPER_X",
                        "large-v3",
                        "hello",
                        List.of(
                                new AnimeDubTranscriptImportRequest.Word(
                                        0,
                                        "hello",
                                        1.0,
                                        1.4,
                                        0.9
                                )
                        )
                );

        assertThat(
                service.importFullEpisode(
                        sourceContent,
                        request
                )
        ).isSameAs(expected);

        verify(persistence).saveFullEpisode(
                org.mockito.ArgumentMatchers.eq(89L),
                org.mockito.ArgumentMatchers.argThat(
                        transcript ->
                                transcript.sourceFingerprint()
                                        .equals(
                                                "local-source-fingerprint"
                                        )
                                        && transcript.model()
                                        .equals("large-v3")
                                        && transcript.words().size() == 1
                )
        );
    }

    @Test
    void groqFullEpisodePreprocessUsesOneRequestAndPersistsSameFullEpisodeContract() {
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);
        AnimeDubTranscriptPersistenceService persistence =
                mock(AnimeDubTranscriptPersistenceService.class);
        AnimeDubTranscriptCacheService service =
                new AnimeDubTranscriptCacheService(mediaClient, persistence);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(87L);
        sourceContent.setUrl("local-media:///JJK%20S02E02.mkv");

        LocalAnimeMediaClient.Inspection inspection =
                new LocalAnimeMediaClient.Inspection(
                        "JJK S02E02.mkv",
                        1435.0,
                        1920,
                        1080,
                        "24000/1001",
                        "source-fingerprint",
                        "groq-config-fingerprint",
                        List.of()
                );

        LocalAnimeMediaClient.DubTranscriptCacheKey cacheKey =
                new LocalAnimeMediaClient.DubTranscriptCacheKey(
                        "JJK S02E02.mkv",
                        "source-fingerprint",
                        "groq-config-fingerprint",
                        "groq",
                        true
                );

        LocalAnimeMediaClient.DubTranscript response =
                new LocalAnimeMediaClient.DubTranscript(
                        "JJK S02E02.mkv",
                        "source-fingerprint",
                        "groq-config-fingerprint",
                        null,
                        null,
                        1,
                        "en",
                        "GROQ_WHISPER",
                        "whisper-large-v3",
                        "hello world",
                        List.of(
                                new LocalAnimeMediaClient.AlignedWord(
                                        0,
                                        "hello",
                                        1.0,
                                        1.4,
                                        null
                                ),
                                new LocalAnimeMediaClient.AlignedWord(
                                        1,
                                        "world",
                                        1.5,
                                        1.9,
                                        null
                                )
                        )
                );

        AnimeDubTranscriptSnapshot persisted =
                new AnimeDubTranscriptSnapshot(
                        87L,
                        "source-fingerprint",
                        "groq-config-fingerprint",
                        null,
                        null,
                        1,
                        "en",
                        "GROQ_WHISPER",
                        "whisper-large-v3",
                        "hello world",
                        List.of()
                );

        when(mediaClient.inspect("JJK S02E02.mkv"))
                .thenReturn(inspection);
        when(mediaClient.dubTranscriptCacheKey("JJK S02E02.mkv"))
                .thenReturn(cacheKey);
        when(persistence.findFullEpisode(
                87L,
                "source-fingerprint",
                "groq-config-fingerprint"
        )).thenReturn(java.util.Optional.empty());
        when(mediaClient.dubTranscriptFullEpisode(
                "JJK S02E02.mkv",
                null,
                "en"
        )).thenReturn(response);
        when(persistence.saveFullEpisode(87L, response))
                .thenReturn(persisted);

        AnimeDubTranscriptCacheService.PreprocessResult result =
                service.preprocessEpisode(
                        sourceContent,
                        60.0,
                        6.0
                );

        assertThat(result.totalChunks()).isEqualTo(1);
        assertThat(result.transcript()).isSameAs(persisted);

        verify(mediaClient).dubTranscriptFullEpisode(
                "JJK S02E02.mkv",
                null,
                "en"
        );
        verify(persistence).saveFullEpisode(87L, response);
        verify(mediaClient, never()).dubTranscriptWindow(
                eq("JJK S02E02.mkv"),
                org.mockito.ArgumentMatchers.<Integer>any(),
                eq("en"),
                anyDouble(),
                anyDouble()
        );
    }

    @Test
    void preprocessWindowsRejectOverlapEqualToChunkSize() {
        AnimeDubTranscriptCacheService service =
                service();

        assertThatThrownBy(
                () ->
                        service.preprocessWindows(
                                120.0,
                                60.0,
                                60.0
                        )
        )
                .isInstanceOf(
                        IllegalArgumentException.class
                )
                .hasMessageContaining(
                        "overlapSeconds"
                );
    }

    private AnimeDubTranscriptCacheService service() {
        return new AnimeDubTranscriptCacheService(
                mock(LocalAnimeMediaClient.class),
                mock(
                        AnimeDubTranscriptPersistenceService.class
                )
        );
    }

    private CreativeScene scene(
            int order,
            String type,
            double start,
            double end
    ) {
        return new CreativeScene(
                order,
                type,
                Math.max(
                        1,
                        (int) Math.ceil(
                                end - start
                        )
                ),
                List.of(),
                null,
                "PLAY_SOURCE".equals(type)
                        ? "NONE"
                        : "NARRATION_0",
                null,
                null,
                false,
                "NORMAL",
                null,
                null,
                null,
                null,
                start,
                end,
                null,
                null,
                null,
                null,
                null
        );
    }
}