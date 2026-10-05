package com.yatharth.contentplatform.source.anime.workflow;

import com.yatharth.contentplatform.ai.AiRateLimitException;
import com.yatharth.contentplatform.ai.AiTransientException;
import com.yatharth.contentplatform.content.anime.moment.AnimeMomentHookBatchProductionService;
import com.yatharth.contentplatform.content.anime.moment.AnimeMomentHookBatchQueueResponse;
import com.yatharth.contentplatform.content.anime.moment.AnimeMomentHookCandidateQueueResult;
import com.yatharth.contentplatform.content.anime.moment.AnimeMomentHookPipelineService;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobService;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.AnimeAnalysisProxyService;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.dto.AnimeAnalysisProxyResponse;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceResult;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptCacheService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSegmentMaterializer;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationService;
import com.yatharth.contentplatform.source.anime.video.AnimeEpisodeVideoAnalysisService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.time.format.DateTimeParseException;
import java.util.List;

@Component
@RequiredArgsConstructor
@Slf4j
public class AnimeEpisodeWorkflowProcessor {

    private static final String WORKER_ID = "anime-episode-workflow-1";

    private final AnimeEpisodeWorkflowService workflowService;
    private final AnimeEpisodeWorkflowProperties properties;
    private final SourceContentRepository sourceContentRepository;
    private final AnimeAnalysisProxyService analysisProxyService;
    private final AnimeDubTranscriptCacheService transcriptCacheService;
    private final AnimeDubTranscriptSegmentMaterializer transcriptSegmentMaterializer;
    private final AnimeDubTranscriptVerificationService transcriptVerificationService;
    private final AnimeEpisodeVideoAnalysisService videoAnalysisService;
    private final LocalAnimeMediaClient localAnimeMediaClient;
    private final AnimeEpisodeIntelligenceService episodeIntelligenceService;
    private final AnimeMomentHookPipelineService momentHookPipelineService;
    private final AnimeMomentHookBatchProductionService batchProductionService;
    private final MediaProcessingJobService mediaProcessingJobService;

    @Scheduled(fixedDelay = 1000, scheduler = "animeWorkflowTaskScheduler")
    public void processNext() {
        AnimeEpisodeWorkflow workflow = workflowService.claimNext(WORKER_ID);

        if (workflow == null) {
            return;
        }

        Long workflowId = workflow.getId();
        Long sourceContentId = workflow.getSourceContent().getId();
        AnimeEpisodeWorkflowStage stage = workflow.getStage();

        try {
            switch (stage) {
                case ANALYSIS_PROXY -> processAnalysisProxy(
                        workflowId,
                        sourceContentId
                );
                case AUDIO_PREPROCESSING -> processAudio(
                        workflowId,
                        sourceContentId
                );
                case CAPTION_VALIDATION -> processCaptionValidation(
                        workflowId,
                        sourceContentId
                );
                case VIDEO_PREPROCESSING -> processVideo(
                        workflowId,
                        sourceContentId
                );
                case EPISODE_INTELLIGENCE -> processEpisodeIntelligence(
                        workflow,
                        sourceContentId
                );
                case PREPROCESSING_COMPLETED -> {
                    // This is the explicit Stage 1 / Stage 2 hand-off. READY
                    // workflows are never claimed, so reaching this branch would
                    // indicate manually corrupted queue state.
                    throw new IllegalStateException(
                            "Preprocessing-completed workflow must wait for an explicit creative start"
                    );
                }
                case MOMENT_HOOK_PLANNING -> processPlanning(
                        workflow,
                        sourceContentId
                );
                case MEDIA_RENDERING -> processMediaRendering(
                        workflowId,
                        sourceContentId,
                        workflow.getDiscoveredCandidateCount()
                );
                case COMPLETED -> workflowService.complete(
                        workflowId,
                        false
                );
            }
        } catch (Exception exception) {
            String errorMessage = exception.getMessage() != null
                    ? exception.getMessage()
                    : exception.getClass().getSimpleName();

            boolean indefinitelyRetryable = isTransientAiFailure(exception);

            log.error(
                    "[ANIME-WORKFLOW] Stage failed. workflowId={}, sourceContentId={}, stage={}, indefinitelyRetryable={}, error={}",
                    workflowId,
                    sourceContentId,
                    stage,
                    indefinitelyRetryable,
                    errorMessage,
                    exception
            );

            workflowService.handleFailure(
                    workflowId,
                    errorMessage,
                    indefinitelyRetryable
            );
        }
    }

    private void processAnalysisProxy(
            Long workflowId,
            Long sourceContentId
    ) {
        log.info(
                "[ANIME-WORKFLOW] ANALYSIS_PROXY started. workflowId={}, sourceContentId={}",
                workflowId,
                sourceContentId
        );

        AnimeAnalysisProxyResponse proxy = analysisProxyService.create(
                sourceContentId
        );

        workflowService.completeAnalysisProxy(
                workflowId,
                proxy.sourceFingerprint(),
                proxy.proxyConfigFingerprint(),
                proxy.proxyFileName(),
                proxy.durationSeconds()
        );
    }

    private void processAudio(
            Long workflowId,
            Long sourceContentId
    ) {
        SourceContent sourceContent = sourceContent(sourceContentId);

        log.info(
                "[ANIME-WORKFLOW] AUDIO_PREPROCESSING started. workflowId={}, sourceContentId={}",
                workflowId,
                sourceContentId
        );

        AnimeDubTranscriptCacheService.PreprocessResult preprocessResult =
                transcriptCacheService.preprocessEpisode(
                        sourceContent,
                        properties.audioChunkSeconds(),
                        properties.audioOverlapSeconds()
                );

        transcriptSegmentMaterializer.ensureSegments(
                sourceContent,
                preprocessResult.transcript()
        );

        workflowService.advance(
                workflowId,
                AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING,
                AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING
        );
    }

    private void processCaptionValidation(
            Long workflowId,
            Long sourceContentId
    ) {
        log.info(
                "[ANIME-WORKFLOW] CAPTION_VALIDATION started. workflowId={}, sourceContentId={}",
                workflowId,
                sourceContentId
        );

        if (transcriptVerificationService.findReady(sourceContentId).isEmpty()) {
            workflowService.markWaitingForCaptionValidation(workflowId);
            return;
        }

        workflowService.advance(
                workflowId,
                AnimeEpisodeWorkflowStage.CAPTION_VALIDATION,
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE
        );
    }

    private void processVideo(
            Long workflowId,
            Long sourceContentId
    ) {
        SourceContent sourceContent = sourceContent(sourceContentId);

        log.info(
                "[ANIME-WORKFLOW] VIDEO_PREPROCESSING started. workflowId={}, sourceContentId={}",
                workflowId,
                sourceContentId
        );

        videoAnalysisService.preprocess(sourceContent);

        workflowService.advance(
                workflowId,
                AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING,
                AnimeEpisodeWorkflowStage.CAPTION_VALIDATION
        );
    }

    private void processEpisodeIntelligence(
            AnimeEpisodeWorkflow workflow,
            Long sourceContentId
    ) {
        Long workflowId = workflow.getId();
        SourceContent sourceContent = sourceContent(sourceContentId);
        String relativePath = relativePath(sourceContent);

        log.info(
                "[ANIME-WORKFLOW] EPISODE_INTELLIGENCE started. workflowId={}, sourceContentId={}",
                workflowId,
                sourceContentId
        );

        LocalAnimeMediaClient.Inspection inspection =
                localAnimeMediaClient.inspect(relativePath);

        AnimeEpisodeIntelligenceResult cached =
                episodeIntelligenceService.findCached(
                        sourceContent,
                        inspection.sourceFingerprint()
                );

        if (cached == null && episodeIntelligenceService.requiresExternalSubmission()) {
            log.info(
                    "[ANIME-WORKFLOW] Waiting for external Episode Intelligence. workflowId={}, sourceContentId={}, fingerprint={}",
                    workflowId,
                    sourceContentId,
                    inspection.sourceFingerprint()
            );
            workflowService.markWaitingForEpisodeIntelligence(workflowId);
            return;
        }

        if (cached == null) {
            GeminiAsset asset = reusableGeminiAsset(
                    workflow,
                    inspection.sourceFingerprint()
            );

            if (asset == null) {
                log.info(
                        "[ANIME-WORKFLOW] Preparing/uploading Gemini episode video. workflowId={}, sourceContentId={}",
                        workflowId,
                        sourceContentId
                );

                LocalAnimeMediaClient.GeminiVideoUpload upload =
                        localAnimeMediaClient.geminiVideoUpload(relativePath);

                validateGeminiUpload(upload, inspection);

                Instant expiresAt = parseInstant(upload.expirationTime());
                workflowService.saveGeminiAsset(
                        workflowId,
                        upload.sourceFingerprint(),
                        upload.geminiFileName(),
                        upload.geminiVideoUri(),
                        upload.mimeType(),
                        expiresAt
                );

                asset = new GeminiAsset(
                        upload.geminiVideoUri(),
                        upload.mimeType(),
                        expiresAt
                );
            } else {
                log.info(
                        "[ANIME-WORKFLOW] Reusing cached Gemini file asset. workflowId={}, sourceContentId={}, expiresAt={}",
                        workflowId,
                        sourceContentId,
                        asset.expiresAt()
                );
            }

            episodeIntelligenceService.analyze(
                    sourceContent,
                    inspection.sourceFingerprint(),
                    inspection.durationSeconds(),
                    asset.videoUri(),
                    asset.mimeType()
            );
        }

        workflowService.advance(
                workflowId,
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE,
                AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED
        );

        log.info(
                "[ANIME-WORKFLOW] PREPROCESSING COMPLETED including Episode Intelligence. workflowId={}, sourceContentId={}. Waiting for explicit /creative start.",
                workflowId,
                sourceContentId
        );
    }

    private void processPlanning(
            AnimeEpisodeWorkflow workflow,
            Long sourceContentId
    ) {
        List<CandidateMoment> candidates =
                workflowService.loadDiscoveredCandidates(workflow);

        if (candidates.isEmpty()) {
            log.info(
                    "[ANIME-WORKFLOW] Discovering Moment Hook candidates. workflowId={}, sourceContentId={}",
                    workflow.getId(),
                    sourceContentId
            );

            candidates = momentHookPipelineService.discoverCandidates(
                    sourceContentId
            );

            workflowService.saveDiscoveredCandidates(
                    workflow.getId(),
                    candidates
            );
        }

        log.info(
                "[ANIME-WORKFLOW] Planning and queueing {} persisted candidates. workflowId={}, sourceContentId={}",
                candidates.size(),
                workflow.getId(),
                sourceContentId
        );

        AnimeMomentHookBatchQueueResponse result =
                batchProductionService.queueCandidates(
                        sourceContentId,
                        candidates
                );

        boolean operatorPaused = workflowService.isPaused(workflow.getId());
        if (operatorPaused) {
            // Pause wins even if it arrived while AI planning was already in flight.
            // The scheduler is serialized, so no creative job can be claimed between
            // this reconciliation and the pause application.
            mediaProcessingJobService.pauseCreativeJobsForSource(sourceContentId);
        }

        if (result.planningFailedCount() > 0) {
            // Candidate production is independent: successfully planned candidates
            // may render while only the failed candidates are replanned on the next
            // workflow attempt. A failure in one candidate must not invalidate the
            // other candidates or the cached episode preprocessing.
            boolean allPlanningFailuresRetryable =
                    result.candidates().stream()
                            .filter(candidate -> !candidate.planningSucceeded())
                            .allMatch(AnimeMomentHookCandidateQueueResult::retryablePlanningError);

            String message =
                    "Anime Moment Hook planning is incomplete: "
                            + result.planningFailedCount()
                            + " of "
                            + result.discoveredCandidateCount()
                            + " candidates failed planning/enqueue";

            if (allPlanningFailuresRetryable) {
                throw new AiTransientException(message);
            }

            throw new IllegalStateException(message);
        }

        if (result.queuedOrExistingCount()
                != result.discoveredCandidateCount()) {
            throw new IllegalStateException(
                    "Anime Moment Hook queue count does not match discovered candidate count"
            );
        }

        // Fresh/validated plans are now available for every candidate. Respect an
        // operator pause that may have arrived while AI planning was in flight.
        if (!operatorPaused) {
            mediaProcessingJobService.resumeCreativeJobsForSource(sourceContentId);
        }

        workflowService.advance(
                workflow.getId(),
                AnimeEpisodeWorkflowStage.MOMENT_HOOK_PLANNING,
                AnimeEpisodeWorkflowStage.MEDIA_RENDERING
        );
    }

    private void processMediaRendering(
            Long workflowId,
            Long sourceContentId,
            Integer expectedCandidateCount
    ) {
        List<MediaProcessingJob> jobs =
                mediaProcessingJobService.findCurrentCreativeJobsForSource(
                        sourceContentId
                );

        int expected = expectedCandidateCount == null
                ? 0
                : expectedCandidateCount;

        if (expected > 0 && jobs.size() < expected) {
            throw new IllegalStateException(
                    "Anime media queue contains fewer candidate jobs than expected. expected="
                            + expected + ", actual=" + jobs.size()
            );
        }

        boolean active = jobs.stream().anyMatch(job ->
                job.getStatus() == MediaProcessingJobStatus.QUEUED
                        || job.getStatus() == MediaProcessingJobStatus.PROCESSING
        );

        if (active) {
            workflowService.deferMediaPolling(
                    workflowId,
                    properties.mediaPollSeconds()
            );
            return;
        }

        if (jobs.isEmpty()) {
            throw new IllegalStateException(
                    "Anime workflow reached media rendering without candidate media jobs"
            );
        }

        boolean hasFailures = jobs.stream().anyMatch(job ->
                job.getStatus() == MediaProcessingJobStatus.FAILED
        );

        workflowService.complete(
                workflowId,
                hasFailures
        );
    }

    private GeminiAsset reusableGeminiAsset(
            AnimeEpisodeWorkflow workflow,
            String sourceFingerprint
    ) {
        if (workflow.getGeminiVideoUri() == null
                || workflow.getGeminiVideoUri().isBlank()
                || workflow.getGeminiMimeType() == null
                || workflow.getGeminiMimeType().isBlank()
                || workflow.getGeminiSourceFingerprint() == null
                || !workflow.getGeminiSourceFingerprint().equals(sourceFingerprint)
                || workflow.getGeminiFileExpiresAt() == null
                || !workflow.getGeminiFileExpiresAt().isAfter(
                        Instant.now().plusSeconds(300)
                )) {
            return null;
        }

        return new GeminiAsset(
                workflow.getGeminiVideoUri(),
                workflow.getGeminiMimeType(),
                workflow.getGeminiFileExpiresAt()
        );
    }

    private void validateGeminiUpload(
            LocalAnimeMediaClient.GeminiVideoUpload upload,
            LocalAnimeMediaClient.Inspection inspection
    ) {
        if (upload == null
                || upload.geminiVideoUri() == null
                || upload.geminiVideoUri().isBlank()
                || upload.geminiFileName() == null
                || upload.geminiFileName().isBlank()
                || upload.mimeType() == null
                || upload.mimeType().isBlank()
                || !"ACTIVE".equalsIgnoreCase(upload.state())) {
            throw new IllegalStateException(
                    "Media worker did not return an ACTIVE Gemini video asset"
            );
        }

        if (!inspection.sourceFingerprint().equals(upload.sourceFingerprint())) {
            throw new IllegalStateException(
                    "Local anime source changed while Gemini proxy was being prepared"
            );
        }
    }

    private Instant parseInstant(String value) {
        if (value == null || value.isBlank()) {
            return null;
        }
        try {
            return Instant.parse(value);
        } catch (DateTimeParseException exception) {
            throw new IllegalStateException(
                    "Media worker returned invalid Gemini file expirationTime: " + value,
                    exception
            );
        }
    }

    private String relativePath(SourceContent sourceContent) {
        String sourceUrl = sourceContent.getUrl();
        String prefix = "local-media:///";

        if (sourceUrl == null || !sourceUrl.startsWith(prefix)) {
            throw new IllegalArgumentException(
                    "Episode Intelligence requires local-media source content"
            );
        }

        return URLDecoder.decode(
                sourceUrl.substring(prefix.length()),
                StandardCharsets.UTF_8
        ).replace('\\', '/');
    }

    private record GeminiAsset(
            String videoUri,
            String mimeType,
            Instant expiresAt
    ) {
    }

    private SourceContent sourceContent(Long sourceContentId) {
        return sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found with id: " + sourceContentId
                ));
    }

    private boolean isTransientAiFailure(Throwable throwable) {
        Throwable cursor = throwable;
        while (cursor != null) {
            if (cursor instanceof AiTransientException
                    || cursor instanceof AiRateLimitException) {
                return true;
            }
            cursor = cursor.getCause();
        }
        return false;
    }
}


