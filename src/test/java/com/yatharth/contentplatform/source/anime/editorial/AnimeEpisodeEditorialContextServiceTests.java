package com.yatharth.contentplatform.source.anime.editorial;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.content.moment.render.VideoShotEdit;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptCorrectionService;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptWordCorrection;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptPersistenceService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationResponse;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationService;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationSpanStatus;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationStatus;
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
        AnimeDubTranscriptVerificationService verificationService =
                mock(AnimeDubTranscriptVerificationService.class);
        AnimeEpisodeVideoAnalysisService videoAnalysisService =
                mock(AnimeEpisodeVideoAnalysisService.class);

        AnimeEpisodeEditorialContextService service =
                new AnimeEpisodeEditorialContextService(
                        sourceContentRepository,
                        mediaClient,
                        transcriptPersistenceService,
                        correctionService,
                        verificationService,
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
        when(verificationService.findReady(86L))
                .thenReturn(Optional.empty());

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

    @Test
    void readyTv2VerificationOverridesLegacyCorrectionsAndSupportsInsertionsAndSuppressions() {
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);
        AnimeDubTranscriptPersistenceService transcriptPersistenceService =
                mock(AnimeDubTranscriptPersistenceService.class);
        AnimeDubTranscriptCorrectionService correctionService =
                mock(AnimeDubTranscriptCorrectionService.class);
        AnimeDubTranscriptVerificationService verificationService =
                mock(AnimeDubTranscriptVerificationService.class);
        AnimeEpisodeVideoAnalysisService videoAnalysisService =
                mock(AnimeEpisodeVideoAnalysisService.class);

        AnimeEpisodeEditorialContextService service =
                new AnimeEpisodeEditorialContextService(
                        sourceContentRepository,
                        mediaClient,
                        transcriptPersistenceService,
                        correctionService,
                        verificationService,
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

        List<SourceDialogueWord> sourceWords = List.of(
                new SourceDialogueWord(0, "he", 1.0, 1.2, 0.99),
                new SourceDialogueWord(1, "tipped", 1.21, 1.6, 0.61),
                new SourceDialogueWord(2, "uh", 1.61, 1.7, 0.35),
                new SourceDialogueWord(3, "it", 1.71, 1.9, 0.98)
        );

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
                "he tipped uh it",
                sourceWords
        )));

        AnimeDubTranscriptWordCorrection legacyCorrection =
                new AnimeDubTranscriptWordCorrection();
        legacyCorrection.setStartTimeSeconds(1.21);
        legacyCorrection.setEndTimeSeconds(1.6);
        legacyCorrection.setOriginalText("tipped");
        legacyCorrection.setCorrectedText("chipped");
        legacyCorrection.setCorrectionConfidence(0.92);
        legacyCorrection.setReason("Legacy correction");
        legacyCorrection.setModel("legacy-model");

        when(correctionService.findAll(
                86L,
                "source-fingerprint",
                "whisper-config"
        )).thenReturn(List.of(legacyCorrection));

        AnimeDubTranscriptVerificationResponse readyVerification =
                new AnimeDubTranscriptVerificationResponse(
                        86L,
                        "source-fingerprint",
                        "whisper-config",
                        "raw-fingerprint",
                        "anime-dub-transcript-verification-v1",
                        "gpt-5.6-sol",
                        AnimeDubTranscriptVerificationStatus.READY,
                        true,
                        4,
                        4,
                        1,
                        1,
                        0,
                        "verified-fingerprint",
                        "he chipped hard it",
                        List.of(
                                new AnimeDubTranscriptVerificationResponse.VerifiedSpan(
                                        0,
                                        0,
                                        0,
                                        1.0,
                                        1.2,
                                        AnimeDubTranscriptVerificationSpanStatus.VERIFIED_UNCHANGED,
                                        0.99,
                                        null,
                                        List.of(new AnimeDubTranscriptVerificationResponse.WhisperWord(
                                                0, "he", 1.0, 1.2, 0.99
                                        )),
                                        List.of("he")
                                ),
                                new AnimeDubTranscriptVerificationResponse.VerifiedSpan(
                                        1,
                                        1,
                                        1,
                                        1.21,
                                        1.6,
                                        AnimeDubTranscriptVerificationSpanStatus.VERIFIED_CORRECTED,
                                        0.99,
                                        "Recovered missing emphasis",
                                        List.of(new AnimeDubTranscriptVerificationResponse.WhisperWord(
                                                1, "tipped", 1.21, 1.6, 0.61
                                        )),
                                        List.of("chipped", "hard")
                                ),
                                new AnimeDubTranscriptVerificationResponse.VerifiedSpan(
                                        2,
                                        2,
                                        2,
                                        1.61,
                                        1.7,
                                        AnimeDubTranscriptVerificationSpanStatus.SUPPRESSED_NON_SPEECH,
                                        0.99,
                                        "ASR filler",
                                        List.of(new AnimeDubTranscriptVerificationResponse.WhisperWord(
                                                2, "uh", 1.61, 1.7, 0.35
                                        )),
                                        List.of()
                                ),
                                new AnimeDubTranscriptVerificationResponse.VerifiedSpan(
                                        3,
                                        3,
                                        3,
                                        1.71,
                                        1.9,
                                        AnimeDubTranscriptVerificationSpanStatus.VERIFIED_UNCHANGED,
                                        0.99,
                                        null,
                                        List.of(new AnimeDubTranscriptVerificationResponse.WhisperWord(
                                                3, "it", 1.71, 1.9, 0.98
                                        )),
                                        List.of("it")
                                )
                        )
                );
        when(verificationService.findReady(86L))
                .thenReturn(Optional.of(readyVerification));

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

        assertThat(response.transcript().wordCount()).isEqualTo(4);
        assertThat(response.transcript().effectiveText())
                .isEqualTo("he chipped hard it");
        assertThat(response.transcript().words().get(1).effectiveText())
                .isEqualTo("chipped hard");
        assertThat(response.transcript().words().get(1).correctionModel())
                .isEqualTo("gpt-5.6-sol");
        assertThat(response.transcript().words().get(2).effectiveText())
                .isEmpty();
        assertThat(response.transcript().words().get(2).corrected())
                .isTrue();
        assertThat(response.transcript().words().get(2).correctionReason())
                .isEqualTo("ASR filler");
    }

    @Test
    void readyTv2VerificationChangesEditorialContextFingerprintEvenWhenWordsAreUnchanged() {
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);
        AnimeDubTranscriptPersistenceService transcriptPersistenceService =
                mock(AnimeDubTranscriptPersistenceService.class);
        AnimeDubTranscriptCorrectionService correctionService =
                mock(AnimeDubTranscriptCorrectionService.class);
        AnimeDubTranscriptVerificationService verificationService =
                mock(AnimeDubTranscriptVerificationService.class);
        AnimeEpisodeVideoAnalysisService videoAnalysisService =
                mock(AnimeEpisodeVideoAnalysisService.class);

        AnimeEpisodeEditorialContextService service =
                new AnimeEpisodeEditorialContextService(
                        sourceContentRepository,
                        mediaClient,
                        transcriptPersistenceService,
                        correctionService,
                        verificationService,
                        videoAnalysisService
                );

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setTitle("Episode 1");
        sourceContent.setDescription("Test episode");
        sourceContent.setUrl("local-media:///episode.mkv");

        when(sourceContentRepository.findById(86L)).thenReturn(Optional.of(sourceContent));
        when(mediaClient.inspect("episode.mkv")).thenReturn(new LocalAnimeMediaClient.Inspection(
                "episode.mkv", 1440.0, 1920, 1080, "24000/1001",
                "source-fingerprint", "whisper-config", List.of()
        ));
        when(transcriptPersistenceService.findCovering(
                86L, "source-fingerprint", "whisper-config", 0.0, 1440.0
        )).thenReturn(Optional.of(new AnimeDubTranscriptSnapshot(
                86L, "source-fingerprint", "whisper-config", 0.0, 1440.0, 1,
                "en", "whisperx", "large-v3", "hello",
                List.of(new SourceDialogueWord(0, "hello", 1.0, 1.3, 0.99))
        )));
        when(correctionService.findAll(86L, "source-fingerprint", "whisper-config"))
                .thenReturn(List.of());
        when(videoAnalysisService.findCachedEpisodeAnalysis(sourceContent, "source-fingerprint"))
                .thenReturn(new AnimeEpisodeVideoAnalysisService.EpisodeAnalysisSnapshot(
                        "source-fingerprint", "anime-shot-v1", 1440.0, 60, 0, List.of()
                ));

        when(verificationService.findReady(86L)).thenReturn(Optional.empty());
        String before = service.get(86L).contextFingerprint();

        AnimeDubTranscriptVerificationResponse readyVerification =
                new AnimeDubTranscriptVerificationResponse(
                        86L, "source-fingerprint", "whisper-config", "raw-fingerprint",
                        "anime-dub-transcript-verification-v1", "gpt-5.6-sol",
                        AnimeDubTranscriptVerificationStatus.READY, true,
                        1, 1, 0, 0, 0,
                        "verified-fingerprint", "hello",
                        List.of(new AnimeDubTranscriptVerificationResponse.VerifiedSpan(
                                0, 0, 0, 1.0, 1.3,
                                AnimeDubTranscriptVerificationSpanStatus.VERIFIED_UNCHANGED,
                                0.99, null,
                                List.of(new AnimeDubTranscriptVerificationResponse.WhisperWord(
                                        0, "hello", 1.0, 1.3, 0.99
                                )),
                                List.of("hello")
                        ))
                );
        when(verificationService.findReady(86L))
                .thenReturn(Optional.of(readyVerification));
        String after = service.get(86L).contextFingerprint();

        assertThat(after).isNotEqualTo(before);
    }


    @Test
    void readyVerificationConfigWinsWhenCurrentMediaWorkerTranscriptionConfigChanges() {
        SourceContentRepository sourceContentRepository = mock(SourceContentRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);
        AnimeDubTranscriptPersistenceService transcriptPersistenceService =
                mock(AnimeDubTranscriptPersistenceService.class);
        AnimeDubTranscriptCorrectionService correctionService =
                mock(AnimeDubTranscriptCorrectionService.class);
        AnimeDubTranscriptVerificationService verificationService =
                mock(AnimeDubTranscriptVerificationService.class);
        AnimeEpisodeVideoAnalysisService videoAnalysisService =
                mock(AnimeEpisodeVideoAnalysisService.class);

        AnimeEpisodeEditorialContextService service =
                new AnimeEpisodeEditorialContextService(
                        sourceContentRepository,
                        mediaClient,
                        transcriptPersistenceService,
                        correctionService,
                        verificationService,
                        videoAnalysisService
                );

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setTitle("Episode 1");
        sourceContent.setDescription("Test episode");
        sourceContent.setUrl("local-media:///episode.mkv");

        when(sourceContentRepository.findById(86L)).thenReturn(Optional.of(sourceContent));
        when(mediaClient.inspect("episode.mkv")).thenReturn(new LocalAnimeMediaClient.Inspection(
                "episode.mkv", 1440.0, 1920, 1080, "24000/1001",
                "source-fingerprint", "current-groq-config", List.of()
        ));

        AnimeDubTranscriptVerificationResponse readyVerification =
                new AnimeDubTranscriptVerificationResponse(
                        86L, "source-fingerprint", "verified-whisper-config", "raw-fingerprint",
                        "anime-dub-transcript-verification-v2", "gpt-5.6-sol",
                        AnimeDubTranscriptVerificationStatus.READY, true,
                        1, 1, 0, 0, 0,
                        "verified-fingerprint", "hello",
                        List.of(new AnimeDubTranscriptVerificationResponse.VerifiedSpan(
                                0, 0, 0, 1.0, 1.3,
                                AnimeDubTranscriptVerificationSpanStatus.VERIFIED_UNCHANGED,
                                0.99, null,
                                List.of(new AnimeDubTranscriptVerificationResponse.WhisperWord(
                                        0, "hello", 1.0, 1.3, 0.99
                                )),
                                List.of("hello")
                        ))
                );
        when(verificationService.getReady(86L)).thenReturn(readyVerification);
        when(verificationService.findReady(86L)).thenReturn(Optional.of(readyVerification));

        when(transcriptPersistenceService.findCovering(
                86L, "source-fingerprint", "verified-whisper-config", 0.0, 1440.0
        )).thenReturn(Optional.of(new AnimeDubTranscriptSnapshot(
                86L, "source-fingerprint", "verified-whisper-config", 0.0, 1440.0, 1,
                "en", "WHISPER_X", "distil-large-v3", "hello",
                List.of(new SourceDialogueWord(0, "hello", 1.0, 1.3, 0.99))
        )));
        when(correctionService.findAll(
                86L, "source-fingerprint", "verified-whisper-config"
        )).thenReturn(List.of());
        when(videoAnalysisService.findCachedEpisodeAnalysis(
                sourceContent, "source-fingerprint"
        )).thenReturn(new AnimeEpisodeVideoAnalysisService.EpisodeAnalysisSnapshot(
                "source-fingerprint", "anime-shot-v1", 1440.0, 60, 0, List.of()
        ));

        AnimeEpisodeEditorialContextResponse response = service.get(86L);

        assertThat(response.transcriptionConfigFingerprint())
                .isEqualTo("verified-whisper-config");
        assertThat(response.transcript().engine()).isEqualTo("WHISPER_X");
        assertThat(response.transcript().effectiveText()).isEqualTo("hello");
    }


}
