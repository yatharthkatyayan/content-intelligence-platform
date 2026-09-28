package com.yatharth.contentplatform.source.anime.video;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowProperties;
import com.yatharth.contentplatform.source.entity.SourceContent;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyDouble;
import static org.mockito.ArgumentMatchers.anyList;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeEpisodeVideoAnalysisServiceTests {

    @Test
    void dividesEpisodeIntoStablePreprocessingChunks() {
        AnimeEpisodeVideoAnalysisService service = service(
                mock(AnimeEpisodeVideoAnalysisRepository.class),
                mock(AnimeEpisodeVideoAnalysisChunkRepository.class),
                mock(LocalAnimeMediaClient.class)
        );

        List<LocalAnimeMediaClient.ShotAnalysisSceneRequest> chunks =
                service.buildChunks(1454.423, 60);

        assertThat(chunks).hasSize(25);
        assertThat(chunks.get(0).sceneOrder()).isZero();
        assertThat(chunks.get(0).startTimeSeconds()).isEqualTo(0.0);
        assertThat(chunks.get(0).endTimeSeconds()).isEqualTo(60.0);
        assertThat(chunks.get(24).startTimeSeconds()).isEqualTo(1440.0);
        assertThat(chunks.get(24).endTimeSeconds()).isEqualTo(1454.423);
    }

    @Test
    void analyzesAndPersistsOneChunkAtATime() {
        AnimeEpisodeVideoAnalysisRepository repository =
                mock(AnimeEpisodeVideoAnalysisRepository.class);
        AnimeEpisodeVideoAnalysisChunkRepository chunkRepository =
                mock(AnimeEpisodeVideoAnalysisChunkRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);

        when(mediaClient.inspect("episode.mkv"))
                .thenReturn(inspection(125.0));
        when(repository.findBySourceContentIdAndSourceFingerprintAndAnalysisVersion(
                86L,
                "fingerprint-1",
                AnimeEpisodeVideoAnalysisService.ANALYSIS_VERSION
        )).thenReturn(Optional.empty());
        when(chunkRepository
                .findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndStartTimeSecondsAndEndTimeSeconds(
                        anyLong(), anyString(), anyString(), anyDouble(), anyDouble()
                ))
                .thenReturn(Optional.empty());
        when(mediaClient.shotAnalysis(anyString(), anyList()))
                .thenAnswer(invocation -> {
                    List<LocalAnimeMediaClient.ShotAnalysisSceneRequest> scenes =
                            invocation.getArgument(1);
                    LocalAnimeMediaClient.ShotAnalysisSceneRequest scene = scenes.getFirst();
                    return new LocalAnimeMediaClient.ShotAnalysis(
                            "episode.mkv",
                            List.of(new LocalAnimeMediaClient.ShotEdit(
                                    scene.sceneOrder(),
                                    scene.startTimeSeconds(),
                                    scene.endTimeSeconds(),
                                    "FIT_BLUR",
                                    "STATIC",
                                    1,
                                    0.5,
                                    0.9
                            ))
                    );
                });

        AnimeEpisodeVideoAnalysisService service =
                service(repository, chunkRepository, mediaClient);

        AnimeEpisodeVideoAnalysisService.PreprocessResult result =
                service.preprocess(sourceContent());

        ArgumentCaptor<List<LocalAnimeMediaClient.ShotAnalysisSceneRequest>> captor =
                ArgumentCaptor.forClass(List.class);
        verify(mediaClient, times(3)).shotAnalysis(anyString(), captor.capture());
        assertThat(captor.getAllValues())
                .allSatisfy(batch -> assertThat(batch).hasSize(1));
        verify(chunkRepository, times(3)).saveAndFlush(any(AnimeEpisodeVideoAnalysisChunk.class));
        verify(repository).saveAndFlush(any(AnimeEpisodeVideoAnalysis.class));

        assertThat(result.editCount()).isEqualTo(3);
        assertThat(result.cacheHit()).isFalse();
    }

    @Test
    void reusesCompletedChunksAndOnlyAnalyzesMissingChunks() {
        AnimeEpisodeVideoAnalysisRepository repository =
                mock(AnimeEpisodeVideoAnalysisRepository.class);
        AnimeEpisodeVideoAnalysisChunkRepository chunkRepository =
                mock(AnimeEpisodeVideoAnalysisChunkRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);

        when(mediaClient.inspect("episode.mkv"))
                .thenReturn(inspection(125.0));
        when(repository.findBySourceContentIdAndSourceFingerprintAndAnalysisVersion(
                86L,
                "fingerprint-1",
                AnimeEpisodeVideoAnalysisService.ANALYSIS_VERSION
        )).thenReturn(Optional.empty());

        AnimeEpisodeVideoAnalysisChunk firstChunk = new AnimeEpisodeVideoAnalysisChunk();
        firstChunk.setEditsJson("[]");
        firstChunk.setEditCount(0);

        when(chunkRepository
                .findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndStartTimeSecondsAndEndTimeSeconds(
                        86L,
                        "fingerprint-1",
                        AnimeEpisodeVideoAnalysisService.ANALYSIS_VERSION,
                        0.0,
                        60.0
                ))
                .thenReturn(Optional.of(firstChunk));
        when(chunkRepository
                .findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndStartTimeSecondsAndEndTimeSeconds(
                        86L,
                        "fingerprint-1",
                        AnimeEpisodeVideoAnalysisService.ANALYSIS_VERSION,
                        60.0,
                        120.0
                ))
                .thenReturn(Optional.empty());
        when(chunkRepository
                .findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndStartTimeSecondsAndEndTimeSeconds(
                        86L,
                        "fingerprint-1",
                        AnimeEpisodeVideoAnalysisService.ANALYSIS_VERSION,
                        120.0,
                        125.0
                ))
                .thenReturn(Optional.empty());

        when(mediaClient.shotAnalysis(anyString(), anyList()))
                .thenReturn(new LocalAnimeMediaClient.ShotAnalysis("episode.mkv", List.of()));

        AnimeEpisodeVideoAnalysisService service =
                service(repository, chunkRepository, mediaClient);

        service.preprocess(sourceContent());

        verify(mediaClient, times(2)).shotAnalysis(anyString(), anyList());
        verify(chunkRepository, times(2)).saveAndFlush(any(AnimeEpisodeVideoAnalysisChunk.class));
    }

    private AnimeEpisodeVideoAnalysisService service(
            AnimeEpisodeVideoAnalysisRepository repository,
            AnimeEpisodeVideoAnalysisChunkRepository chunkRepository,
            LocalAnimeMediaClient mediaClient
    ) {
        return new AnimeEpisodeVideoAnalysisService(
                repository,
                chunkRepository,
                mediaClient,
                new ObjectMapper(),
                new AnimeEpisodeWorkflowProperties(
                        8,
                        30,
                        900,
                        5,
                        60.0,
                        6.0,
                        60
                )
        );
    }

    private SourceContent sourceContent() {
        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///episode.mkv");
        return sourceContent;
    }

    private LocalAnimeMediaClient.Inspection inspection(double durationSeconds) {
        return new LocalAnimeMediaClient.Inspection(
                "episode.mkv",
                durationSeconds,
                1920,
                1080,
                "24000/1001",
                "fingerprint-1",
                "transcription-config",
                List.of()
        );
    }
}
