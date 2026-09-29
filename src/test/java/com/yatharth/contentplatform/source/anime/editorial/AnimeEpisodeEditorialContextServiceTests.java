package com.yatharth.contentplatform.source.anime.editorial;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.content.moment.render.VideoShotEdit;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptCorrectionService;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptWordCorrection;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptPersistenceService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.anime.video.AnimeEpisodeVideoAnalysisService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

class AnimeEpisodeEditorialContextServiceTests {

    @Test
    void contextPreservesWhisperWordAndExposesCorrectionAsEffectiveText() {
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);
        AnimeDubTranscriptPersistenceService transcriptPersistenceService =
                mock(AnimeDubTranscriptPersistenceService.class);
        AnimeDubTranscriptCorrectionService correctionService =
                mock(AnimeDubTranscriptCorrectionService.class);
        AnimeEpisodeVideoAnalysisService videoAnalysisService =
                mock(AnimeEpisodeVideoAnalysisService.class);

        AnimeEpisodeEditorialContextService service =
                new AnimeEpisodeEditorialContextService(
                        sourceContentRepository,
                        mediaClient,
                        transcriptPersistenceService,
                        correctionService,
                        videoAnalysisService
                );

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setTitle("Episode 1");
        sourceContent.setDescription("Test episode");
        sourceContent.setUrl("local-media:///episode.mkv");

        when(sourceContentRepository.findById(86L))
                .thenReturn(Optional.of(sourceContent));
        when(mediaClient.inspect("episode.mkv"))
                .thenReturn(new LocalAnimeMediaClient.Inspection(
                        "episode.mkv",
                        1440.0,
                        1920,
                        1080,
                        "24000/1001",
                        "source-fingerprint",
                        "whisper-config",
                        List.of()
                ));

        when(transcriptPersistenceService.findCovering(
                86L,
                "source-fingerprint",
                "whisper-config",
                0.0,
                1440.0
        )).thenReturn(Optional.of(new AnimeDubTranscriptSnapshot(
                86L,
                "source-fingerprint",
                "whisper-config",
                0.0,
                1440.0,
                1,
                "en",
                "whisperx",
                "large-v3",
                "he tipped it",
                List.of(
                        new SourceDialogueWord(0, "he", 1.0, 1.2, 0.99),
                        new SourceDialogueWord(1, "tipped", 1.21, 1.6, 0.61),
                        new SourceDialogueWord(2, "it", 1.61, 1.8, 0.98)
                )
        )));

        AnimeDubTranscriptWordCorrection correction =
                new AnimeDubTranscriptWordCorrection();
        correction.setStartTimeSeconds(1.21);
        correction.setEndTimeSeconds(1.6);
        correction.setOriginalText("tipped");
        correction.setCorrectedText("chipped");
        correction.setCorrectionConfidence(0.97);
        correction.setReason("Contextual correction");
        correction.setModel("gpt-5.6-sol");

        when(correctionService.findAll(
                86L,
                "source-fingerprint",
                "whisper-config"
        )).thenReturn(List.of(correction));

        when(videoAnalysisService.findCachedEpisodeAnalysis(
                sourceContent,
                "source-fingerprint"
        )).thenReturn(new AnimeEpisodeVideoAnalysisService.EpisodeAnalysisSnapshot(
                "source-fingerprint",
                "anime-shot-v1",
                1440.0,
                60,
                1,
                List.of(new VideoShotEdit(
                        0,
                        0.0,
                        4.0,
                        "PORTRAIT_FOCUS",
                        "STATIC",
                        1,
                        0.48,
                        0.92
                ))
        ));

        AnimeEpisodeEditorialContextResponse response = service.get(86L);

        assertThat(response.contextVersion())
                .isEqualTo("anime-editorial-context-v1");
        assertThat(response.contextFingerprint()).hasSize(64);
        assertThat(response.transcript().effectiveText())
                .isEqualTo("he chipped it");
        assertThat(response.transcript().words().get(1).originalText())
                .isEqualTo("tipped");
        assertThat(response.transcript().words().get(1).effectiveText())
                .isEqualTo("chipped");
        assertThat(response.transcript().words().get(1).corrected())
                .isTrue();
        assertThat(response.videoAnalysis().editCount()).isEqualTo(1);
    }
}
