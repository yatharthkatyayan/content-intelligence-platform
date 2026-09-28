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
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptCacheService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSegmentMaterializer;
import com.yatharth.contentplatform.source.anime.video.AnimeEpisodeVideoAnalysisService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.List;

@Component
@RequiredArgsConstructor
@Slf4j
public class AnimeEpisodeWorkflowProcessor {

    private static final String WORKER_ID = "anime-episode-workflow-1";

    private final AnimeEpisodeWorkflowService workflowService;
    private final AnimeEpisodeWorkflowProperties properties;
    private final SourceContentRepository sourceContentRepository;
    private final AnimeDubTranscriptCacheService transcriptCacheService;
    private final AnimeDubTranscriptSegmentMaterializer transcriptSegmentMaterializer;
    private final AnimeEpisodeVideoAnalysisService videoAnalysisService;
    private final AnimeMomentHookPipelineService momentHookPipelineService;
    private final AnimeMomentHookBatchProductionService batchProductionService;
    private final MediaProcessingJobService mediaProcessingJobService;

    @Scheduled(fixedDelay = 1000)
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
                case AUDIO_PREPROCESSING -> processAudio(
                        workflowId,
                        sourceContentId
                );
                case VIDEO_PREPROCESSING -> processVideo(
                        workflowId,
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
                AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED
        );

        log.info(
                "[ANIME-WORKFLOW] PREPROCESSING COMPLETED. workflowId={}, sourceContentId={}. Waiting for explicit /creative start.",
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
                mediaProcessingJobService.findCreativeJobsForSource(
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
