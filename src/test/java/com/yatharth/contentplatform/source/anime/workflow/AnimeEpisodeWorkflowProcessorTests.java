package com.yatharth.contentplatform.source.anime.workflow;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobService;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.source.anime.AnimeAnalysisProxyService;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.dto.AnimeAnalysisProxyResponse;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceResult;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptCacheService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSegmentMaterializer;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationService;
import com.yatharth.contentplatform.source.anime.video.AnimeEpisodeVideoAnalysisService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyDouble;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeEpisodeWorkflowProcessorTests {

    @Test
    void analysisProxyCompletesBeforeAudioPreprocessing() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        AnimeAnalysisProxyService analysisProxyService =
                mock(AnimeAnalysisProxyService.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.ANALYSIS_PROXY,
                0
        );
        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);
        when(analysisProxyService.create(85L))
                .thenReturn(new AnimeAnalysisProxyResponse(
                        85L,
                        "JJK episode",
                        "source-fingerprint",
                        "proxy-config",
                        "anime-analysis-source.mp4",
                        "/app/analysis-proxy/anime-analysis-source.mp4",
                        1440.0,
                        854,
                        480,
                        50_000_000L,
                        false
                ));

        AnimeEpisodeWorkflowProcessor processor =
                new AnimeEpisodeWorkflowProcessor(
                        workflowService,
                        new AnimeEpisodeWorkflowProperties(
                                8, 30, 900, 5, 60.0, 6.0, 60
                        ),
                        sourceContentRepository,
                        analysisProxyService,
                        mock(AnimeDubTranscriptCacheService.class),
                        mock(AnimeDubTranscriptSegmentMaterializer.class),
                        mock(AnimeDubTranscriptVerificationService.class),
                        mock(AnimeEpisodeVideoAnalysisService.class),
                        mock(LocalAnimeMediaClient.class),
                        mock(AnimeEpisodeIntelligenceService.class),
                        null,
                        null,
                        mock(MediaProcessingJobService.class)
                );

        processor.processNext();

        verify(workflowService).completeAnalysisProxy(
                7L,
                "source-fingerprint",
                "proxy-config",
                "anime-analysis-source.mp4",
                1440.0
        );
    }

    @Test
    void audioPreprocessingAdvancesDirectlyToVideoPreprocessing() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        AnimeDubTranscriptCacheService transcriptCacheService =
                mock(AnimeDubTranscriptCacheService.class);
        AnimeDubTranscriptSegmentMaterializer segmentMaterializer =
                mock(AnimeDubTranscriptSegmentMaterializer.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING,
                0
        );
        SourceContent sourceContent = workflow.getSourceContent();
        sourceContent.setUrl("local-media:///jjk-episode.mkv");

        AnimeDubTranscriptSnapshot snapshot =
                mock(AnimeDubTranscriptSnapshot.class);
        AnimeDubTranscriptCacheService.PreprocessResult preprocessResult =
                mock(AnimeDubTranscriptCacheService.PreprocessResult.class);

        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);
        when(sourceContentRepository.findById(85L))
                .thenReturn(Optional.of(sourceContent));
        when(transcriptCacheService.preprocessEpisode(
                sourceContent,
                60.0,
                6.0
        )).thenReturn(preprocessResult);
        when(preprocessResult.transcript()).thenReturn(snapshot);

        AnimeEpisodeWorkflowProcessor processor =
                new AnimeEpisodeWorkflowProcessor(
                        workflowService,
                        new AnimeEpisodeWorkflowProperties(
                                8, 30, 900, 5, 60.0, 6.0, 60
                        ),
                        sourceContentRepository,
                        mock(AnimeAnalysisProxyService.class),
                        transcriptCacheService,
                        segmentMaterializer,
                        mock(AnimeDubTranscriptVerificationService.class),
                        mock(AnimeEpisodeVideoAnalysisService.class),
                        mock(LocalAnimeMediaClient.class),
                        mock(AnimeEpisodeIntelligenceService.class),
                        null,
                        null,
                        mock(MediaProcessingJobService.class)
                );

        processor.processNext();

        verify(segmentMaterializer).ensureSegments(sourceContent, snapshot);
        verify(workflowService).advance(
                7L,
                AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING,
                AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING
        );
    }

    @Test
    void videoPreprocessingAdvancesToCaptionCorrection() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        AnimeEpisodeVideoAnalysisService videoAnalysisService =
                mock(AnimeEpisodeVideoAnalysisService.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING,
                0
        );
        SourceContent sourceContent = workflow.getSourceContent();
        sourceContent.setUrl("local-media:///jjk-episode.mkv");

        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);
        when(sourceContentRepository.findById(85L))
                .thenReturn(Optional.of(sourceContent));

        AnimeEpisodeWorkflowProcessor processor =
                new AnimeEpisodeWorkflowProcessor(
                        workflowService,
                        new AnimeEpisodeWorkflowProperties(
                                8, 30, 900, 5, 60.0, 6.0, 60
                        ),
                        sourceContentRepository,
                        mock(AnimeAnalysisProxyService.class),
                        mock(AnimeDubTranscriptCacheService.class),
                        mock(AnimeDubTranscriptSegmentMaterializer.class),
                        mock(AnimeDubTranscriptVerificationService.class),
                        videoAnalysisService,
                        mock(LocalAnimeMediaClient.class),
                        mock(AnimeEpisodeIntelligenceService.class),
                        null,
                        null,
                        mock(MediaProcessingJobService.class)
                );

        processor.processNext();

        verify(videoAnalysisService).preprocess(sourceContent);
        verify(workflowService).advance(
                7L,
                AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING,
                AnimeEpisodeWorkflowStage.CAPTION_VALIDATION
        );
    }

    @Test
    void completesWorkflowAfterAllCandidateMediaJobsComplete() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.MEDIA_RENDERING,
                3
        );
        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);

        when(mediaJobService.findCurrentCreativeJobsForSource(85L))
                .thenReturn(List.of(
                        mediaJob(MediaProcessingJobStatus.COMPLETED),
                        mediaJob(MediaProcessingJobStatus.COMPLETED),
                        mediaJob(MediaProcessingJobStatus.COMPLETED)
                ));

        processor(
                workflowService,
                mock(SourceContentRepository.class),
                mock(LocalAnimeMediaClient.class),
                mock(AnimeEpisodeIntelligenceService.class),
                mediaJobService
        ).processNext();

        verify(workflowService).complete(7L, false);
    }

    @Test
    void reportsCompletedWithFailuresAfterMediaRetriesAreExhausted() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.MEDIA_RENDERING,
                2
        );
        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);

        when(mediaJobService.findCurrentCreativeJobsForSource(85L))
                .thenReturn(List.of(
                        mediaJob(MediaProcessingJobStatus.COMPLETED),
                        mediaJob(MediaProcessingJobStatus.FAILED)
                ));

        processor(
                workflowService,
                mock(SourceContentRepository.class),
                mock(LocalAnimeMediaClient.class),
                mock(AnimeEpisodeIntelligenceService.class),
                mediaJobService
        ).processNext();

        verify(workflowService).complete(7L, true);
    }


    @Test
    void missingCaptionValidationWaitsAfterVideoPreprocessing() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        AnimeDubTranscriptVerificationService verificationService =
                mock(AnimeDubTranscriptVerificationService.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.CAPTION_VALIDATION,
                0
        );
        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);
        when(verificationService.findReady(85L))
                .thenReturn(Optional.empty());

        AnimeEpisodeWorkflowProcessor processor =
                new AnimeEpisodeWorkflowProcessor(
                        workflowService,
                        new AnimeEpisodeWorkflowProperties(
                                8, 30, 900, 5, 60.0, 6.0, 60
                        ),
                        sourceContentRepository,
                        mock(AnimeAnalysisProxyService.class),
                        mock(AnimeDubTranscriptCacheService.class),
                        mock(AnimeDubTranscriptSegmentMaterializer.class),
                        verificationService,
                        mock(AnimeEpisodeVideoAnalysisService.class),
                        mock(LocalAnimeMediaClient.class),
                        mock(AnimeEpisodeIntelligenceService.class),
                        null,
                        null,
                        mock(MediaProcessingJobService.class)
                );

        processor.processNext();

        verify(workflowService)
                .markWaitingForCaptionValidation(7L);
        verify(workflowService, never()).advance(
                7L,
                AnimeEpisodeWorkflowStage.CAPTION_VALIDATION,
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE
        );
    }

    @Test
    void cachedEpisodeIntelligenceCompletesStageWithoutGeminiReupload() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);
        AnimeEpisodeIntelligenceService intelligenceService =
                mock(AnimeEpisodeIntelligenceService.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE,
                0
        );
        SourceContent sourceContent = workflow.getSourceContent();
        sourceContent.setUrl("local-media:///bleach-episode.mkv");

        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);
        when(sourceContentRepository.findById(85L))
                .thenReturn(Optional.of(sourceContent));
        when(mediaClient.inspect("bleach-episode.mkv"))
                .thenReturn(inspection("fingerprint-1"));
        when(intelligenceService.findCached(sourceContent, "fingerprint-1"))
                .thenReturn(new AnimeEpisodeIntelligenceResult(
                        "cached",
                        List.of(),
                        List.of(),
                        List.of()
                ));

        processor(
                workflowService,
                sourceContentRepository,
                mediaClient,
                intelligenceService,
                mock(MediaProcessingJobService.class)
        ).processNext();

        verify(mediaClient, never()).geminiVideoUpload(any());
        verify(intelligenceService, never()).analyze(
                any(), any(), anyDouble(), any(), any()
        );
        verify(workflowService).advance(
                7L,
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE,
                AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED
        );
    }

    @Test
    void externalEpisodeIntelligenceStopsWorkflowWithoutUploadingToGemini() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);
        AnimeEpisodeIntelligenceService intelligenceService =
                mock(AnimeEpisodeIntelligenceService.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE,
                0
        );
        SourceContent sourceContent = workflow.getSourceContent();
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);
        when(sourceContentRepository.findById(85L))
                .thenReturn(Optional.of(sourceContent));
        when(mediaClient.inspect("jjk-s02e01.mkv"))
                .thenReturn(inspection("fingerprint-external"));
        when(intelligenceService.findCached(sourceContent, "fingerprint-external"))
                .thenReturn(null);
        when(intelligenceService.requiresExternalSubmission())
                .thenReturn(true);

        processor(
                workflowService,
                sourceContentRepository,
                mediaClient,
                intelligenceService,
                mock(MediaProcessingJobService.class)
        ).processNext();

        verify(workflowService).markWaitingForEpisodeIntelligence(7L);
        verify(mediaClient, never()).geminiVideoUpload(any());
        verify(intelligenceService, never()).analyze(
                any(), any(), anyDouble(), any(), any()
        );
        verify(workflowService, never()).advance(
                7L,
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE,
                AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED
        );
    }

    @Test
    void reusesPersistedGeminiAssetWhenIntelligenceRetryRunsBeforeExpiry() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);
        AnimeEpisodeIntelligenceService intelligenceService =
                mock(AnimeEpisodeIntelligenceService.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE,
                0
        );
        SourceContent sourceContent = workflow.getSourceContent();
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");
        workflow.setGeminiSourceFingerprint("fingerprint-retry");
        workflow.setGeminiVideoUri("https://generativelanguage.googleapis.com/v1beta/files/retry123");
        workflow.setGeminiMimeType("video/mp4");
        workflow.setGeminiFileExpiresAt(Instant.now().plusSeconds(3600));

        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);
        when(sourceContentRepository.findById(85L))
                .thenReturn(Optional.of(sourceContent));
        when(mediaClient.inspect("jjk-s02e01.mkv"))
                .thenReturn(inspection("fingerprint-retry"));
        when(intelligenceService.findCached(sourceContent, "fingerprint-retry"))
                .thenReturn(null);

        processor(
                workflowService,
                sourceContentRepository,
                mediaClient,
                intelligenceService,
                mock(MediaProcessingJobService.class)
        ).processNext();

        verify(mediaClient, never()).geminiVideoUpload(any());
        verify(intelligenceService).analyze(
                sourceContent,
                "fingerprint-retry",
                1440.0,
                "https://generativelanguage.googleapis.com/v1beta/files/retry123",
                "video/mp4"
        );
        verify(workflowService).advance(
                7L,
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE,
                AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED
        );
    }

    @Test
    void uploadsEpisodeOncePersistsGeminiAssetAndRunsEpisodeIntelligence() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        LocalAnimeMediaClient mediaClient = mock(LocalAnimeMediaClient.class);
        AnimeEpisodeIntelligenceService intelligenceService =
                mock(AnimeEpisodeIntelligenceService.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE,
                0
        );
        SourceContent sourceContent = workflow.getSourceContent();
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        Instant expiresAt = Instant.now().plusSeconds(3600);

        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);
        when(sourceContentRepository.findById(85L))
                .thenReturn(Optional.of(sourceContent));
        when(mediaClient.inspect("jjk-s02e01.mkv"))
                .thenReturn(inspection("fingerprint-2"));
        when(intelligenceService.findCached(sourceContent, "fingerprint-2"))
                .thenReturn(null);
        when(mediaClient.geminiVideoUpload("jjk-s02e01.mkv"))
                .thenReturn(new LocalAnimeMediaClient.GeminiVideoUpload(
                        "jjk-s02e01.mkv",
                        "fingerprint-2",
                        1440.0,
                        "files/abc123",
                        "https://generativelanguage.googleapis.com/v1beta/files/abc123",
                        "video/mp4",
                        "ACTIVE",
                        expiresAt.toString(),
                        123456L
                ));

        processor(
                workflowService,
                sourceContentRepository,
                mediaClient,
                intelligenceService,
                mock(MediaProcessingJobService.class)
        ).processNext();

        verify(workflowService).saveGeminiAsset(
                7L,
                "fingerprint-2",
                "files/abc123",
                "https://generativelanguage.googleapis.com/v1beta/files/abc123",
                "video/mp4",
                expiresAt
        );
        verify(intelligenceService).analyze(
                sourceContent,
                "fingerprint-2",
                1440.0,
                "https://generativelanguage.googleapis.com/v1beta/files/abc123",
                "video/mp4"
        );
        verify(workflowService).advance(
                7L,
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE,
                AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED
        );
    }

    private AnimeEpisodeWorkflowProcessor processor(
            AnimeEpisodeWorkflowService workflowService,
            SourceContentRepository sourceContentRepository,
            LocalAnimeMediaClient mediaClient,
            AnimeEpisodeIntelligenceService intelligenceService,
            MediaProcessingJobService mediaJobService
    ) {
        return new AnimeEpisodeWorkflowProcessor(
                workflowService,
                new AnimeEpisodeWorkflowProperties(
                        8,
                        30,
                        900,
                        5,
                        60.0,
                        6.0,
                        60
                ),
                sourceContentRepository,
                mock(AnimeAnalysisProxyService.class),
                mock(AnimeDubTranscriptCacheService.class),
                mock(AnimeDubTranscriptSegmentMaterializer.class),
                mock(AnimeDubTranscriptVerificationService.class),
                mock(AnimeEpisodeVideoAnalysisService.class),
                mediaClient,
                intelligenceService,
                null,
                null,
                mediaJobService
        );
    }

    private AnimeEpisodeWorkflow workflow(
            AnimeEpisodeWorkflowStage stage,
            int candidateCount
    ) {
        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(85L);

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(7L);
        workflow.setSourceContent(sourceContent);
        workflow.setStage(stage);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.PROCESSING);
        workflow.setRetryCount(0);
        workflow.setDiscoveredCandidateCount(candidateCount);
        return workflow;
    }

    private LocalAnimeMediaClient.Inspection inspection(String fingerprint) {
        return new LocalAnimeMediaClient.Inspection(
                "episode.mkv",
                1440.0,
                1920,
                1080,
                "24000/1001",
                fingerprint,
                "whisperx-v1",
                List.of()
        );
    }

    private MediaProcessingJob mediaJob(MediaProcessingJobStatus status) {
        MediaProcessingJob job = new MediaProcessingJob();
        job.setStatus(status);
        return job;
    }
}


