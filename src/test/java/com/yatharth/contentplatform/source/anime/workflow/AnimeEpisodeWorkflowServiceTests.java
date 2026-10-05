package com.yatharth.contentplatform.source.anime.workflow;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoMoreInteractions;
import static org.mockito.Mockito.when;

class AnimeEpisodeWorkflowServiceTests {

    @Test
    void recoverInterruptedProcessingRequeuesDeadWorkerLease() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(93L);
        sourceContent.setUrl("local-media:///jjk-s02e17.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(8L);
        workflow.setSourceContent(sourceContent);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.PROCESSING);
        workflow.setStage(AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING);
        workflow.setWorkerId("anime-episode-workflow-1");
        workflow.setRetryCount(0);

        AnimeEpisodeWorkflowNotificationService notificationService =
                mock(AnimeEpisodeWorkflowNotificationService.class);

        when(workflowRepository.findAllByStatus(
                AnimeEpisodeWorkflowStatus.PROCESSING
        )).thenReturn(List.of(workflow));

        AnimeEpisodeWorkflowService service =
                new AnimeEpisodeWorkflowService(
                        workflowRepository,
                        sourceContentRepository,
                        properties(),
                        new ObjectMapper(),
                        notificationService
                );

        int recovered = service.recoverInterruptedProcessing();

        assertThat(recovered).isEqualTo(1);
        assertThat(workflow.getStatus())
                .isEqualTo(AnimeEpisodeWorkflowStatus.QUEUED);
        assertThat(workflow.getWorkerId()).isNull();
        assertThat(workflow.getNextAttemptAt()).isNull();
        assertThat(workflow.getErrorMessage())
                .contains("Recovered interrupted workflow");
        verify(workflowRepository).saveAll(List.of(workflow));
        verify(workflowRepository).flush();
        verify(notificationService).queued(8L, 93L);
    }

    @Test
    void startsNewEpisodeAtQueuedAnalysisProxyStage() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(91L);
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        when(sourceContentRepository.findById(91L))
                .thenReturn(Optional.of(sourceContent));
        when(workflowRepository.findBySourceContentId(91L))
                .thenReturn(Optional.empty());
        when(workflowRepository.saveAndFlush(any(AnimeEpisodeWorkflow.class)))
                .thenAnswer(invocation -> {
                    AnimeEpisodeWorkflow workflow = invocation.getArgument(0);
                    workflow.setId(11L);
                    workflow.onCreate();
                    return workflow;
                });

        AnimeEpisodeWorkflowService service =
                new AnimeEpisodeWorkflowService(
                        workflowRepository,
                        sourceContentRepository,
                        properties(),
                        new ObjectMapper(),
                        mock(AnimeEpisodeWorkflowNotificationService.class)
                );

        AnimeEpisodeWorkflowResponse response = service.startPreprocessing(91L);

        assertThat(response.sourceContentId()).isEqualTo(91L);
        assertThat(response.status()).isEqualTo(AnimeEpisodeWorkflowStatus.QUEUED);
        assertThat(response.stage()).isEqualTo(AnimeEpisodeWorkflowStage.ANALYSIS_PROXY);
        assertThat(response.retryCount()).isZero();
    }


    @Test
    void preprocessingRequestDoesNotRewriteAlreadyProcessingWorkflow() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        AnimeEpisodeWorkflowNotificationService notificationService =
                mock(AnimeEpisodeWorkflowNotificationService.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(100L);
        sourceContent.setUrl("local-media:///jjk-s02e12.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(10L);
        workflow.setSourceContent(sourceContent);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.PROCESSING);
        workflow.setStage(AnimeEpisodeWorkflowStage.ANALYSIS_PROXY);
        workflow.setWorkerId("anime-episode-workflow-1");
        workflow.setRetryCount(0);

        when(sourceContentRepository.findById(100L))
                .thenReturn(Optional.of(sourceContent));
        when(workflowRepository.findBySourceContentId(100L))
                .thenReturn(Optional.of(workflow));

        AnimeEpisodeWorkflowService service =
                new AnimeEpisodeWorkflowService(
                        workflowRepository,
                        sourceContentRepository,
                        properties(),
                        new ObjectMapper(),
                        notificationService
                );

        AnimeEpisodeWorkflowResponse response =
                service.startPreprocessing(100L);

        assertThat(response.status())
                .isEqualTo(AnimeEpisodeWorkflowStatus.PROCESSING);
        assertThat(response.stage())
                .isEqualTo(AnimeEpisodeWorkflowStage.ANALYSIS_PROXY);
        assertThat(response.workerId())
                .isEqualTo("anime-episode-workflow-1");
        verify(workflowRepository, never())
                .saveAndFlush(any(AnimeEpisodeWorkflow.class));
        verifyNoMoreInteractions(notificationService);
    }

    @Test
    void batchPreprocessingCoalescesQueuedNotification() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        AnimeEpisodeWorkflowNotificationService notificationService =
                mock(AnimeEpisodeWorkflowNotificationService.class);

        SourceContent first = new SourceContent();
        first.setId(91L);
        first.setUrl("local-media:///jjk-s02e06.mkv");

        SourceContent second = new SourceContent();
        second.setId(92L);
        second.setUrl("local-media:///jjk-s02e09.mkv");

        when(sourceContentRepository.findById(91L))
                .thenReturn(Optional.of(first));
        when(sourceContentRepository.findById(92L))
                .thenReturn(Optional.of(second));
        when(workflowRepository.findBySourceContentId(91L))
                .thenReturn(Optional.empty());
        when(workflowRepository.findBySourceContentId(92L))
                .thenReturn(Optional.empty());
        when(workflowRepository.saveAndFlush(any(AnimeEpisodeWorkflow.class)))
                .thenAnswer(invocation -> {
                    AnimeEpisodeWorkflow workflow = invocation.getArgument(0);
                    if (workflow.getId() == null) {
                        workflow.setId(workflow.getSourceContent().getId() + 1000);
                        workflow.onCreate();
                    }
                    return workflow;
                });

        AnimeEpisodeWorkflowService service =
                new AnimeEpisodeWorkflowService(
                        workflowRepository,
                        sourceContentRepository,
                        properties(),
                        new ObjectMapper(),
                        notificationService
                );

        List<AnimeEpisodeWorkflowResponse> responses =
                service.startPreprocessingBatch(List.of(91L, 92L, 91L));

        assertThat(responses).hasSize(2);
        assertThat(responses)
                .allSatisfy(response -> {
                    assertThat(response.status())
                            .isEqualTo(AnimeEpisodeWorkflowStatus.QUEUED);
                    assertThat(response.stage())
                            .isEqualTo(AnimeEpisodeWorkflowStage.ANALYSIS_PROXY);
                });

        verify(notificationService)
                .batchQueued(List.of(91L, 92L), 2L);
        verifyNoMoreInteractions(notificationService);
    }

    @Test
    void proxyCompletionResumesAtFirstIncompleteStage() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(100L);
        sourceContent.setUrl("local-media:///jjk-s02e12.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(10L);
        workflow.setSourceContent(sourceContent);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.PROCESSING);
        workflow.setStage(AnimeEpisodeWorkflowStage.ANALYSIS_PROXY);
        workflow.setAudioCompletedAt(Instant.now());
        workflow.setRetryCount(0);

        when(workflowRepository.findById(10L))
                .thenReturn(Optional.of(workflow));

        AnimeEpisodeWorkflowService service =
                new AnimeEpisodeWorkflowService(
                        workflowRepository,
                        sourceContentRepository,
                        properties(),
                        new ObjectMapper(),
                        mock(AnimeEpisodeWorkflowNotificationService.class)
                );

        service.completeAnalysisProxy(
                10L,
                "source-fingerprint",
                "proxy-config",
                "anime-analysis-source.mp4",
                1435.132
        );

        assertThat(workflow.getAnalysisProxyCompletedAt()).isNotNull();
        assertThat(workflow.getStage())
                .isEqualTo(AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING);
        assertThat(workflow.getStatus())
                .isEqualTo(AnimeEpisodeWorkflowStatus.QUEUED);
        verify(workflowRepository).save(workflow);
    }

    @Test
    void proxyBackfillWithAudioAndVideoCompleteMovesToCaptionValidation() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(100L);
        sourceContent.setUrl("local-media:///jjk-s02e12.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(10L);
        workflow.setSourceContent(sourceContent);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.PROCESSING);
        workflow.setStage(AnimeEpisodeWorkflowStage.ANALYSIS_PROXY);
        workflow.setAudioCompletedAt(Instant.now());
        workflow.setVideoCompletedAt(Instant.now());
        workflow.setRetryCount(0);

        when(workflowRepository.findById(10L))
                .thenReturn(Optional.of(workflow));

        AnimeEpisodeWorkflowService service =
                new AnimeEpisodeWorkflowService(
                        workflowRepository,
                        sourceContentRepository,
                        properties(),
                        new ObjectMapper(),
                        mock(AnimeEpisodeWorkflowNotificationService.class)
                );

        service.completeAnalysisProxy(
                10L,
                "source-fingerprint",
                "proxy-config",
                "anime-analysis-source.mp4",
                1435.132
        );

        assertThat(workflow.getStage())
                .isEqualTo(AnimeEpisodeWorkflowStage.CAPTION_VALIDATION);
        assertThat(workflow.getStatus())
                .isEqualTo(AnimeEpisodeWorkflowStatus.QUEUED);
        assertThat(workflow.getAudioCompletedAt()).isNotNull();
        assertThat(workflow.getVideoCompletedAt()).isNotNull();
        assertThat(workflow.getTranscriptVerifiedAt()).isNull();
        verify(workflowRepository).save(workflow);
    }

    @Test
    void proxyCompletionDoesNotRedoAlreadyCompletedPreprocessing() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        AnimeEpisodeWorkflowNotificationService notificationService =
                mock(AnimeEpisodeWorkflowNotificationService.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(1L);
        workflow.setSourceContent(sourceContent);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.PROCESSING);
        workflow.setStage(AnimeEpisodeWorkflowStage.ANALYSIS_PROXY);
        workflow.setAudioCompletedAt(Instant.now());
        workflow.setVideoCompletedAt(Instant.now());
        workflow.setTranscriptVerifiedAt(Instant.now());
        workflow.setIntelligenceCompletedAt(Instant.now());
        workflow.setRetryCount(0);

        when(workflowRepository.findById(1L))
                .thenReturn(Optional.of(workflow));

        AnimeEpisodeWorkflowService service =
                new AnimeEpisodeWorkflowService(
                        workflowRepository,
                        sourceContentRepository,
                        properties(),
                        new ObjectMapper(),
                        notificationService
                );

        service.completeAnalysisProxy(
                1L,
                "source-fingerprint",
                "proxy-config",
                "anime-analysis-source.mp4",
                1435.132
        );

        assertThat(workflow.getStage())
                .isEqualTo(AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED);
        assertThat(workflow.getStatus())
                .isEqualTo(AnimeEpisodeWorkflowStatus.READY);
        verify(workflowRepository).save(workflow);
        verify(notificationService).preprocessingReady(1L, 86L);
    }

    @Test
    void completedPreprocessingBecomesReadyAndWaitsForCreativeStart() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(1L);
        workflow.setSourceContent(sourceContent);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.FAILED);
        workflow.setStage(AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING);
        workflow.setAnalysisProxyCompletedAt(Instant.now());
        workflow.setAnalysisProxySourceFingerprint("source-fingerprint");
        workflow.setAnalysisProxyConfigFingerprint("proxy-config");
        workflow.setAnalysisProxyFileName("anime-analysis-source.mp4");
        workflow.setAnalysisProxyDurationSeconds(1440.0);
        workflow.setAudioCompletedAt(Instant.now());
        workflow.setTranscriptVerifiedAt(Instant.now());
        workflow.setVideoCompletedAt(Instant.now());
        workflow.setIntelligenceCompletedAt(Instant.now());
        workflow.setRetryCount(3);

        when(sourceContentRepository.findById(86L)).thenReturn(Optional.of(sourceContent));
        when(workflowRepository.findBySourceContentId(86L)).thenReturn(Optional.of(workflow));
        when(workflowRepository.saveAndFlush(any(AnimeEpisodeWorkflow.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        AnimeEpisodeWorkflowService service = new AnimeEpisodeWorkflowService(
                workflowRepository, sourceContentRepository, properties(), new ObjectMapper(),
                mock(AnimeEpisodeWorkflowNotificationService.class)
        );

        AnimeEpisodeWorkflowResponse response = service.startPreprocessing(86L);

        assertThat(response.status()).isEqualTo(AnimeEpisodeWorkflowStatus.READY);
        assertThat(response.stage()).isEqualTo(AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED);
        assertThat(response.retryCount()).isZero();
        assertThat(response.nextAttemptAt()).isNull();
    }

    @Test
    void completedProxyAudioAndVideoWaitForCaptionValidation() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(1L);
        workflow.setSourceContent(sourceContent);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.READY);
        workflow.setStage(AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED);
        workflow.setAnalysisProxyCompletedAt(Instant.now());
        workflow.setAnalysisProxySourceFingerprint("source-fingerprint");
        workflow.setAnalysisProxyConfigFingerprint("proxy-config");
        workflow.setAnalysisProxyFileName("anime-analysis-source.mp4");
        workflow.setAnalysisProxyDurationSeconds(1440.0);
        workflow.setAudioCompletedAt(Instant.now());
        workflow.setVideoCompletedAt(Instant.now());
        workflow.setRetryCount(0);

        when(sourceContentRepository.findById(86L)).thenReturn(Optional.of(sourceContent));
        when(workflowRepository.findBySourceContentId(86L)).thenReturn(Optional.of(workflow));
        when(workflowRepository.saveAndFlush(any(AnimeEpisodeWorkflow.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        AnimeEpisodeWorkflowService service = new AnimeEpisodeWorkflowService(
                workflowRepository, sourceContentRepository, properties(), new ObjectMapper(),
                mock(AnimeEpisodeWorkflowNotificationService.class)
        );

        AnimeEpisodeWorkflowResponse response = service.startPreprocessing(86L);

        assertThat(response.status()).isEqualTo(AnimeEpisodeWorkflowStatus.QUEUED);
        assertThat(response.stage()).isEqualTo(
                AnimeEpisodeWorkflowStage.CAPTION_VALIDATION
        );
        assertThat(response.transcriptVerifiedAt()).isNull();
        assertThat(response.intelligenceCompletedAt()).isNull();
    }


    @Test
    void readyCaptionValidationResumesWaitingWorkflowAtEpisodeIntelligence() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(95L);
        sourceContent.setUrl("local-media:///jjk-s03e09.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(12L);
        workflow.setSourceContent(sourceContent);
        workflow.setStatus(
                AnimeEpisodeWorkflowStatus.WAITING_FOR_CAPTION_VALIDATION
        );
        workflow.setStage(AnimeEpisodeWorkflowStage.CAPTION_VALIDATION);
        workflow.setAnalysisProxyCompletedAt(Instant.now());
        workflow.setAnalysisProxySourceFingerprint("source-fingerprint");
        workflow.setAnalysisProxyConfigFingerprint("proxy-config");
        workflow.setAnalysisProxyFileName("anime-analysis-source.mp4");
        workflow.setAnalysisProxyDurationSeconds(1440.0);
        workflow.setAudioCompletedAt(Instant.now());
        workflow.setVideoCompletedAt(Instant.now());
        workflow.setRetryCount(0);

        when(workflowRepository.findBySourceContentId(95L))
                .thenReturn(Optional.of(workflow));
        when(workflowRepository.saveAndFlush(any(AnimeEpisodeWorkflow.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        AnimeEpisodeWorkflowService service = new AnimeEpisodeWorkflowService(
                workflowRepository,
                sourceContentRepository,
                properties(),
                new ObjectMapper(),
                mock(AnimeEpisodeWorkflowNotificationService.class)
        );

        service.recordTranscriptVerificationReady(95L);

        assertThat(workflow.getTranscriptVerifiedAt()).isNotNull();
        assertThat(workflow.getStage())
                .isEqualTo(AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE);
        assertThat(workflow.getStatus())
                .isEqualTo(AnimeEpisodeWorkflowStatus.QUEUED);
    }

    @Test
    void externalEpisodeIntelligenceMovesFromWaitingToReady() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(1L);
        workflow.setSourceContent(sourceContent);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.PROCESSING);
        workflow.setStage(AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE);
        workflow.setAnalysisProxyCompletedAt(Instant.now());
        workflow.setAnalysisProxySourceFingerprint("source-fingerprint");
        workflow.setAnalysisProxyConfigFingerprint("proxy-config");
        workflow.setAnalysisProxyFileName("anime-analysis-source.mp4");
        workflow.setAnalysisProxyDurationSeconds(1440.0);
        workflow.setAudioCompletedAt(Instant.now());
        workflow.setTranscriptVerifiedAt(Instant.now());
        workflow.setVideoCompletedAt(Instant.now());
        workflow.setRetryCount(2);
        workflow.setWorkerId("anime-episode-workflow-1");

        when(workflowRepository.findById(1L)).thenReturn(Optional.of(workflow));
        when(workflowRepository.findBySourceContentId(86L)).thenReturn(Optional.of(workflow));
        when(workflowRepository.saveAndFlush(any(AnimeEpisodeWorkflow.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        AnimeEpisodeWorkflowService service = new AnimeEpisodeWorkflowService(
                workflowRepository, sourceContentRepository, properties(), new ObjectMapper(),
                mock(AnimeEpisodeWorkflowNotificationService.class)
        );

        service.markWaitingForEpisodeIntelligence(1L);

        assertThat(workflow.getStatus())
                .isEqualTo(AnimeEpisodeWorkflowStatus.WAITING_FOR_INTELLIGENCE);
        assertThat(workflow.getWorkerId()).isNull();
        assertThat(workflow.getNextAttemptAt()).isNull();

        service.assertWaitingForEpisodeIntelligence(86L);
        AnimeEpisodeWorkflowResponse response =
                service.completeExternalEpisodeIntelligence(86L);

        assertThat(response.status()).isEqualTo(AnimeEpisodeWorkflowStatus.READY);
        assertThat(response.stage())
                .isEqualTo(AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED);
        assertThat(response.intelligenceCompletedAt()).isNotNull();
        assertThat(response.retryCount()).isZero();
    }

    @Test
    void pauseStopsAutomaticRetryAndCreativeStartQueuesImmediately() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(1L);
        workflow.setSourceContent(sourceContent);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.QUEUED);
        workflow.setStage(AnimeEpisodeWorkflowStage.MOMENT_HOOK_PLANNING);
        workflow.setAnalysisProxyCompletedAt(Instant.now());
        workflow.setAnalysisProxySourceFingerprint("source-fingerprint");
        workflow.setAnalysisProxyConfigFingerprint("proxy-config");
        workflow.setAnalysisProxyFileName("anime-analysis-source.mp4");
        workflow.setAnalysisProxyDurationSeconds(1440.0);
        workflow.setRetryCount(2);
        workflow.setNextAttemptAt(Instant.now().plusSeconds(600));
        workflow.setAudioCompletedAt(Instant.now());
        workflow.setTranscriptVerifiedAt(Instant.now());
        workflow.setVideoCompletedAt(Instant.now());
        workflow.setIntelligenceCompletedAt(Instant.now());

        when(sourceContentRepository.findById(86L)).thenReturn(Optional.of(sourceContent));
        when(workflowRepository.findBySourceContentId(86L)).thenReturn(Optional.of(workflow));
        when(workflowRepository.saveAndFlush(any(AnimeEpisodeWorkflow.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        AnimeEpisodeWorkflowService service = new AnimeEpisodeWorkflowService(
                workflowRepository, sourceContentRepository, properties(), new ObjectMapper(),
                mock(AnimeEpisodeWorkflowNotificationService.class)
        );

        AnimeEpisodeWorkflowResponse paused = service.pause(86L);
        assertThat(paused.status()).isEqualTo(AnimeEpisodeWorkflowStatus.PAUSED);
        assertThat(paused.nextAttemptAt()).isNull();

        AnimeEpisodeWorkflowResponse restarted = service.startCreative(86L);
        assertThat(restarted.status()).isEqualTo(AnimeEpisodeWorkflowStatus.QUEUED);
        assertThat(restarted.stage()).isEqualTo(AnimeEpisodeWorkflowStage.MOMENT_HOOK_PLANNING);
        assertThat(restarted.retryCount()).isZero();
        assertThat(restarted.nextAttemptAt()).isNull();
    }


    @Test
    void explicitCreativeRestartAlwaysReconcilesPlanningBeforeRendering() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(1L);
        workflow.setSourceContent(sourceContent);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.PAUSED);
        workflow.setStage(AnimeEpisodeWorkflowStage.MEDIA_RENDERING);
        workflow.setAnalysisProxyCompletedAt(Instant.now());
        workflow.setAnalysisProxySourceFingerprint("source-fingerprint");
        workflow.setAnalysisProxyConfigFingerprint("proxy-config");
        workflow.setAnalysisProxyFileName("anime-analysis-source.mp4");
        workflow.setAnalysisProxyDurationSeconds(1440.0);
        workflow.setAudioCompletedAt(Instant.now());
        workflow.setTranscriptVerifiedAt(Instant.now());
        workflow.setVideoCompletedAt(Instant.now());
        workflow.setIntelligenceCompletedAt(Instant.now());
        workflow.setPlanningCompletedAt(Instant.now());
        workflow.setRetryCount(2);

        when(sourceContentRepository.findById(86L)).thenReturn(Optional.of(sourceContent));
        when(workflowRepository.findBySourceContentId(86L)).thenReturn(Optional.of(workflow));
        when(workflowRepository.saveAndFlush(any(AnimeEpisodeWorkflow.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        AnimeEpisodeWorkflowService service = new AnimeEpisodeWorkflowService(
                workflowRepository, sourceContentRepository, properties(), new ObjectMapper(),
                mock(AnimeEpisodeWorkflowNotificationService.class)
        );

        AnimeEpisodeWorkflowResponse restarted = service.startCreative(86L);

        assertThat(restarted.status()).isEqualTo(AnimeEpisodeWorkflowStatus.QUEUED);
        assertThat(restarted.stage()).isEqualTo(AnimeEpisodeWorkflowStage.MOMENT_HOOK_PLANNING);
        assertThat(restarted.retryCount()).isZero();
        assertThat(restarted.nextAttemptAt()).isNull();
    }

    private AnimeEpisodeWorkflowProperties properties() {
        return new AnimeEpisodeWorkflowProperties(
                8,
                30,
                900,
                5,
                60.0,
                6.0,
                60
        );
    }
}


