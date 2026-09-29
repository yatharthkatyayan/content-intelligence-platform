package com.yatharth.contentplatform.source.anime.transcript.correction;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProvider;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptPersistenceService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeDubTranscriptCorrectionServiceTests {

    @Test
    void submitPersistsCorrectedTextAgainstAuthoritativeWhisperTiming() {
        AnimeDubTranscriptWordCorrectionRepository correctionRepository =
                mock(AnimeDubTranscriptWordCorrectionRepository.class);
        AnimeDubTranscriptPersistenceService transcriptPersistenceService =
                mock(AnimeDubTranscriptPersistenceService.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);

        AnimeDubTranscriptCorrectionService service =
                new AnimeDubTranscriptCorrectionService(
                        correctionRepository,
                        transcriptPersistenceService,
                        sourceContentRepository,
                        mediaClient,
                        new AnimeEpisodeIntelligenceProperties(
                                "anime-episode-intelligence-v1",
                                "agentic",
                                AnimeEpisodeIntelligenceProvider.EXTERNAL,
                                "gpt-5.6-sol"
                        )
                );

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        LocalAnimeMediaClient.Inspection inspection =
                new LocalAnimeMediaClient.Inspection(
                        "jjk-s02e01.mkv",
                        1440.0,
                        1920,
                        1080,
                        "24000/1001",
                        "source-fingerprint",
                        "whisper-config",
                        List.of()
                );

        AnimeDubTranscriptSnapshot transcript = new AnimeDubTranscriptSnapshot(
                86L,
                "source-fingerprint",
                "whisper-config",
                0.0,
                1440.0,
                1,
                "en",
                "whisperx",
                "large-v3",
                "he tipped his blade",
                List.of(
                        new SourceDialogueWord(0, "he", 10.0, 10.2, 0.99),
                        new SourceDialogueWord(1, "tipped", 10.21, 10.62, 0.62),
                        new SourceDialogueWord(2, "his", 10.63, 10.8, 0.98),
                        new SourceDialogueWord(3, "blade", 10.81, 11.2, 0.98)
                )
        );

        when(sourceContentRepository.findById(86L))
                .thenReturn(Optional.of(sourceContent));
        when(mediaClient.inspect("jjk-s02e01.mkv"))
                .thenReturn(inspection);
        when(transcriptPersistenceService.findCovering(
                86L,
                "source-fingerprint",
                "whisper-config",
                0.0,
                1440.0
        )).thenReturn(Optional.of(transcript));
        when(correctionRepository
                .findBySourceContentIdAndSourceFingerprintAndConfigFingerprintAndStartTimeSecondsAndEndTimeSeconds(
                        86L,
                        "source-fingerprint",
                        "whisper-config",
                        10.21,
                        10.62
                ))
                .thenReturn(Optional.empty());
        when(correctionRepository.save(any()))
                .thenAnswer(invocation -> invocation.getArgument(0));

        AnimeDubTranscriptCorrectionResponse response = service.submit(
                86L,
                new AnimeDubTranscriptCorrectionSubmission(
                        "source-fingerprint",
                        "whisper-config",
                        List.of(
                                new AnimeDubTranscriptCorrectionSubmission.Correction(
                                        1,
                                        "tipped",
                                        "chipped",
                                        0.97,
                                        "Dialogue and visual context indicate blade damage."
                                )
                        )
                )
        );

        ArgumentCaptor<AnimeDubTranscriptWordCorrection> captor =
                ArgumentCaptor.forClass(AnimeDubTranscriptWordCorrection.class);
        verify(correctionRepository).save(captor.capture());

        AnimeDubTranscriptWordCorrection persisted = captor.getValue();
        assertThat(persisted.getOriginalText()).isEqualTo("tipped");
        assertThat(persisted.getCorrectedText()).isEqualTo("chipped");
        assertThat(persisted.getStartTimeSeconds()).isEqualTo(10.21);
        assertThat(persisted.getEndTimeSeconds()).isEqualTo(10.62);
        assertThat(persisted.getModel()).isEqualTo("gpt-5.6-sol");
        assertThat(response.correctionCount()).isEqualTo(1);
    }

    @Test
    void submitRejectsStaleOriginalTextInsteadOfSilentlyChangingTiming() {
        AnimeDubTranscriptWordCorrectionRepository correctionRepository =
                mock(AnimeDubTranscriptWordCorrectionRepository.class);
        AnimeDubTranscriptPersistenceService transcriptPersistenceService =
                mock(AnimeDubTranscriptPersistenceService.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);

        AnimeDubTranscriptCorrectionService service =
                new AnimeDubTranscriptCorrectionService(
                        correctionRepository,
                        transcriptPersistenceService,
                        sourceContentRepository,
                        mediaClient,
                        new AnimeEpisodeIntelligenceProperties(
                                "anime-episode-intelligence-v1",
                                "agentic",
                                AnimeEpisodeIntelligenceProvider.EXTERNAL,
                                "gpt-5.6-sol"
                        )
                );

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///episode.mkv");

        when(sourceContentRepository.findById(86L))
                .thenReturn(Optional.of(sourceContent));
        when(mediaClient.inspect("episode.mkv"))
                .thenReturn(new LocalAnimeMediaClient.Inspection(
                        "episode.mkv",
                        1200.0,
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
                1200.0
        )).thenReturn(Optional.of(new AnimeDubTranscriptSnapshot(
                86L,
                "source-fingerprint",
                "whisper-config",
                0.0,
                1200.0,
                1,
                "en",
                "whisperx",
                "large-v3",
                "Gerard",
                List.of(new SourceDialogueWord(
                        0,
                        "Gerard",
                        100.0,
                        100.4,
                        0.8
                ))
        )));

        assertThatThrownBy(() -> service.submit(
                86L,
                new AnimeDubTranscriptCorrectionSubmission(
                        "source-fingerprint",
                        "whisper-config",
                        List.of(new AnimeDubTranscriptCorrectionSubmission.Correction(
                                0,
                                "Gerald",
                                "Gerard",
                                0.99,
                                "Character name correction"
                        ))
                )
        ))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("originalText does not match WhisperX word");
    }
}
