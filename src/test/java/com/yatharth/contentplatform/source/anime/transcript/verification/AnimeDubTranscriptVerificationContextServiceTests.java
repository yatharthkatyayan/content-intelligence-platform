package com.yatharth.contentplatform.source.anime.transcript.verification;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflow;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowRepository;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptCorrectionService;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptWordCorrection;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptPersistenceService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

class AnimeDubTranscriptVerificationContextServiceTests {

    @Test
    void exportsEveryWhisperWordAndExistingCorrectionsWithoutChangingTiming() {
        SourceContentRepository sourceContentRepository = mock(SourceContentRepository.class);
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        AnimeDubTranscriptPersistenceService transcriptPersistenceService =
                mock(AnimeDubTranscriptPersistenceService.class);
        AnimeDubTranscriptCorrectionService correctionService =
                mock(AnimeDubTranscriptCorrectionService.class);

        AnimeDubTranscriptVerificationContextService service =
                new AnimeDubTranscriptVerificationContextService(
                        sourceContentRepository,
                        workflowRepository,
                        transcriptPersistenceService,
                        correctionService
                );

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setTitle("Jujutsu Kaisen S02E01");
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(1L);
        workflow.setSourceContent(sourceContent);
        workflow.setAnalysisProxyCompletedAt(java.time.Instant.now());
        workflow.setAnalysisProxySourceFingerprint("source-fingerprint");
        workflow.setAnalysisProxyConfigFingerprint("proxy-config");
        workflow.setAnalysisProxyFileName("anime-analysis-source.mp4");
        workflow.setAnalysisProxyDurationSeconds(1435.086);
        workflow.setAudioCompletedAt(java.time.Instant.now());
        workflow.setVideoCompletedAt(java.time.Instant.now());

        AnimeDubTranscriptSnapshot transcript = new AnimeDubTranscriptSnapshot(
                86L,
                "source-fingerprint",
                "whisper-config",
                0.0,
                1435.086,
                1,
                "en",
                "whisperx",
                "distil-large-v3",
                "the star plasma fessel",
                List.of(
                        new SourceDialogueWord(0, "the", 10.0, 10.2, 0.99),
                        new SourceDialogueWord(1, "star", 10.21, 10.5, 0.98),
                        new SourceDialogueWord(2, "plasma", 10.51, 10.9, 0.96),
                        new SourceDialogueWord(3, "fessel", 10.91, 11.4, 0.61)
                )
        );

        AnimeDubTranscriptWordCorrection correction =
                new AnimeDubTranscriptWordCorrection();
        correction.setSourceContentId(86L);
        correction.setSourceFingerprint("source-fingerprint");
        correction.setConfigFingerprint("whisper-config");
        correction.setStartTimeSeconds(10.91);
        correction.setEndTimeSeconds(11.4);
        correction.setOriginalText("fessel");
        correction.setCorrectedText("vessel");
        correction.setCorrectionConfidence(0.99);
        correction.setReason("Jujutsu Kaisen terminology");
        correction.setModel("gpt-5.6-sol");

        when(sourceContentRepository.findById(86L))
                .thenReturn(Optional.of(sourceContent));
        when(workflowRepository.findBySourceContentId(86L))
                .thenReturn(Optional.of(workflow));
        when(transcriptPersistenceService.findBestFullCoverageForEngine(
                86L,
                "source-fingerprint",
                1435.086,
                "WHISPER_X"
        )).thenReturn(Optional.of(transcript));
        when(correctionService.findAll(
                86L,
                "source-fingerprint",
                "whisper-config"
        )).thenReturn(List.of(correction));

        AnimeDubTranscriptVerificationContext result = service.get(86L);

        assertThat(result.verificationContextVersion())
                .isEqualTo("anime-dub-transcript-verification-context-v2");
        assertThat(result.transcriptWindowStartTimeSeconds()).isEqualTo(0.0);
        assertThat(result.transcriptWindowEndTimeSeconds()).isEqualTo(1435.086);
        assertThat(result.analysisProxyArtifactId())
                .isEqualTo("anime-analysis-source.mp4");
        assertThat(result.analysisProxyConfigFingerprint())
                .isEqualTo("proxy-config");
        assertThat(result.analysisProxyDurationSeconds())
                .isEqualTo(1435.086);
        assertThat(result.audioStreamIndex()).isEqualTo(1);
        assertThat(result.wordCount()).isEqualTo(4);
        assertThat(result.existingCorrectionCount()).isEqualTo(1);
        assertThat(result.rawText()).isEqualTo("the star plasma fessel");
        assertThat(result.currentEffectiveText()).isEqualTo("the star plasma vessel");
        assertThat(result.rawTranscriptFingerprint()).hasSize(64);
        assertThat(result.currentEffectiveTranscriptFingerprint()).hasSize(64);
        assertThat(result.currentEffectiveTranscriptFingerprint())
                .isNotEqualTo(result.rawTranscriptFingerprint());

        AnimeDubTranscriptVerificationContext.Word corrected = result.words().get(3);
        assertThat(corrected.wordIndex()).isEqualTo(3);
        assertThat(corrected.originalText()).isEqualTo("fessel");
        assertThat(corrected.currentEffectiveText()).isEqualTo("vessel");
        assertThat(corrected.startTimeSeconds()).isEqualTo(10.91);
        assertThat(corrected.endTimeSeconds()).isEqualTo(11.4);
        assertThat(corrected.whisperConfidence()).isEqualTo(0.61);
        assertThat(corrected.existingCorrection()).isTrue();
        assertThat(corrected.existingCorrectionModel()).isEqualTo("gpt-5.6-sol");
    }

    @Test
    void rejectsExportUntilVideoPreprocessingIsComplete() {
        SourceContentRepository sourceContentRepository = mock(SourceContentRepository.class);
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        AnimeDubTranscriptPersistenceService transcriptPersistenceService =
                mock(AnimeDubTranscriptPersistenceService.class);
        AnimeDubTranscriptCorrectionService correctionService =
                mock(AnimeDubTranscriptCorrectionService.class);

        AnimeDubTranscriptVerificationContextService service =
                new AnimeDubTranscriptVerificationContextService(
                        sourceContentRepository,
                        workflowRepository,
                        transcriptPersistenceService,
                        correctionService
                );

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///episode.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setSourceContent(sourceContent);
        workflow.setAnalysisProxyCompletedAt(java.time.Instant.now());
        workflow.setAnalysisProxySourceFingerprint("source-fingerprint");
        workflow.setAnalysisProxyConfigFingerprint("proxy-config");
        workflow.setAnalysisProxyFileName("anime-analysis-episode.mp4");
        workflow.setAnalysisProxyDurationSeconds(1200.0);
        workflow.setAudioCompletedAt(java.time.Instant.now());

        when(sourceContentRepository.findById(86L))
                .thenReturn(Optional.of(sourceContent));
        when(workflowRepository.findBySourceContentId(86L))
                .thenReturn(Optional.of(workflow));

        assertThatThrownBy(() -> service.get(86L))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("Video preprocessing is not complete");
    }

    @Test
    void rejectsExportUntilTimingAuthoritativeTranscriptExists() {
        SourceContentRepository sourceContentRepository = mock(SourceContentRepository.class);
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        AnimeDubTranscriptPersistenceService transcriptPersistenceService =
                mock(AnimeDubTranscriptPersistenceService.class);
        AnimeDubTranscriptCorrectionService correctionService =
                mock(AnimeDubTranscriptCorrectionService.class);

        AnimeDubTranscriptVerificationContextService service =
                new AnimeDubTranscriptVerificationContextService(
                        sourceContentRepository,
                        workflowRepository,
                        transcriptPersistenceService,
                        correctionService
                );

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///episode.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(2L);
        workflow.setSourceContent(sourceContent);
        workflow.setAnalysisProxyCompletedAt(java.time.Instant.now());
        workflow.setAnalysisProxySourceFingerprint("source-fingerprint");
        workflow.setAnalysisProxyConfigFingerprint("proxy-config");
        workflow.setAnalysisProxyFileName("anime-analysis-episode.mp4");
        workflow.setAnalysisProxyDurationSeconds(1200.0);
        workflow.setAudioCompletedAt(java.time.Instant.now());
        workflow.setVideoCompletedAt(java.time.Instant.now());

        when(sourceContentRepository.findById(86L))
                .thenReturn(Optional.of(sourceContent));
        when(workflowRepository.findBySourceContentId(86L))
                .thenReturn(Optional.of(workflow));
        when(transcriptPersistenceService.findBestFullCoverageForEngine(
                86L,
                "source-fingerprint",
                1200.0,
                "WHISPER_X"
        )).thenReturn(Optional.empty());

        assertThatThrownBy(() -> service.get(86L))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("Timing-authoritative full-episode transcript is not ready");
    }
}
