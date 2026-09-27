package com.yatharth.contentplatform.source.anime.transcript.service;

import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;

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