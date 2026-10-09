package com.yatharth.contentplatform.content.video.media;

import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.pipeline.ProductionJobLogService;
import com.yatharth.contentplatform.content.pipeline.ProductionJobTrackingService;
import com.yatharth.contentplatform.content.pipeline.ProductionStage;
import com.yatharth.contentplatform.content.video.assembly.FfmpegVideoAssemblyEngine;
import com.yatharth.contentplatform.content.video.assembly.VideoAssemblyResult;
import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;
import com.yatharth.contentplatform.content.video.quality.VideoQualityService;
import com.yatharth.contentplatform.content.video.service.VideoService;
import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.service.PublicationService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
@Slf4j
public class MediaProcessingJobProcessor {

    private static final String WORKER_ID = "media-worker-1";

    private final MediaProcessingJobService mediaProcessingJobService;
    private final MediaAssemblyDataService mediaAssemblyDataService;
    private final FfmpegVideoAssemblyEngine videoAssemblyEngine;
    private final MediaWorkerClient mediaWorkerClient;
    private final VideoService videoService;
    private final VideoQualityService videoQualityService;
    private final PublicationService publicationService;
    private final ProductionJobTrackingService productionJobTrackingService;
    private final ProductionJobLogService productionJobLogService;
    private final MediaRetryProperties mediaRetryProperties;

    @Scheduled(fixedDelay = 1000, scheduler = "mediaProcessingTaskScheduler")
    public void processNext() {

        MediaProcessingJob mediaJob =
                mediaProcessingJobService.claimNext(WORKER_ID);

        if (mediaJob == null) {
            return;
        }

        process(mediaJob);
    }

    private void process(MediaProcessingJob mediaJob) {
        MediaProcessingJobType jobType =
                mediaJob.getJobType() == null
                        ? MediaProcessingJobType.STANDARD_ASSEMBLY
                        : mediaJob.getJobType();

        if (jobType == MediaProcessingJobType.CREATIVE_RENDER) {
            processCreativeRender(mediaJob);
            return;
        }

        processStandardAssembly(mediaJob);
    }

    private boolean isRevisionBoundCreativeOutput(
            MediaProcessingJob job,
            CreativeRenderRequest request
    ) {
        if (job == null || job.getRenderRevision() == null
                || !job.getRenderRevision().matches("[0-9a-f]{64}")) {
            return false;
        }
        if (request == null) {
            return job.getCreativeRenderRequestJson() != null;
        }
        String outputName = request.outputName();
        return outputName != null
                && outputName.endsWith(
                        "-r" + job.getRenderRevision().substring(0, 8) + ".mp4"
                );
    }

    private void processCreativeRender(
            MediaProcessingJob mediaJob
    ) {
        Long mediaJobId = mediaJob.getId();
        boolean completedByRecovery = false;

        /*
         * Rendering participates in the media retry lifecycle.
         * Once complete() succeeds, downstream publication work must
         * never requeue the expensive render.
         */
        try {
            CreativeRenderRequest request =
                    mediaProcessingJobService
                            .deserializeCreativeRenderRequest(mediaJob);

            log.info(
                    "[MEDIA WORKER] Creative render started. "
                            + "mediaJobId={}, sourceContentId={}, candidateIndex={}, "
                            + "candidateKey={}, outputName={}",
                    mediaJobId,
                    mediaJob.getSourceContentId(),
                    mediaJob.getCandidateIndex(),
                    mediaJob.getCandidateKey(),
                    request.outputName()
            );

            // The output name is tied to the full persisted render revision.
            // After a failed worker acknowledgement, probe the already-rendered
            // complete MP4 before re-encoding the entire same Short.
            MediaWorkerResponse result = null;
            if (isRevisionBoundCreativeOutput(mediaJob, request)) {
                // Also covers an explicitly requeued FAILED job whose retry
                // counter has been reset. A matching revision filename and a
                // successful full stream probe are both mandatory.
                result = mediaWorkerClient.inspectExistingCreativeRender(request);
            }
            if (result == null) {
                result = mediaWorkerClient.renderCreative(request);
            }

            mediaProcessingJobService.complete(
                    mediaJobId,
                    result.filePath(),
                    result.durationSeconds()
            );

            log.info(
                    "[MEDIA WORKER] Creative render completed. "
                            + "mediaJobId={}, sourceContentId={}, candidateIndex={}, "
                            + "filePath={}, durationSeconds={}",
                    mediaJobId,
                    mediaJob.getSourceContentId(),
                    mediaJob.getCandidateIndex(),
                    result.filePath(),
                    result.durationSeconds()
            );

        } catch (Exception exception) {
            String errorMessage =
                    exception.getMessage() != null
                            ? exception.getMessage()
                            : exception.getClass().getSimpleName();

            log.error(
                    "[MEDIA WORKER] Creative render failed. "
                            + "mediaJobId={}, sourceContentId={}, candidateIndex={}, "
                            + "candidateKey={}, error={}",
                    mediaJobId,
                    mediaJob.getSourceContentId(),
                    mediaJob.getCandidateIndex(),
                    mediaJob.getCandidateKey(),
                    errorMessage,
                    exception
            );

            // A remote exception can occur after the worker finalized the MP4
            // but before the HTTP acknowledgement or DB transition arrived.
            // Only reconcile a complete, inspected, render-revision-bound output.
            // Never interpret mere file existence as render success.
            if (isRevisionBoundCreativeOutput(mediaJob, null)) {
                try {
                    CreativeRenderRequest original =
                            mediaProcessingJobService.deserializeCreativeRenderRequest(mediaJob);
                    if (isRevisionBoundCreativeOutput(mediaJob, original)) {
                        MediaWorkerResponse recovered =
                                mediaWorkerClient.inspectExistingCreativeRender(original);
                        if (recovered != null) {
                            mediaProcessingJobService.complete(
                                    mediaJobId, recovered.filePath(), recovered.durationSeconds()
                            );
                            log.info(
                                    "[MEDIA WORKER] Creative render completion reconciled "
                                            + "after a lost/failed acknowledgement. mediaJobId={}",
                                    mediaJobId
                            );
                            completedByRecovery = true;
                        }
                    }
                } catch (Exception recoveryException) {
                    log.warn(
                            "[MEDIA WORKER] Creative completion reconciliation failed. "
                                    + "mediaJobId={}, error={}",
                            mediaJobId, recoveryException.toString()
                    );
                }
            }

            if (!completedByRecovery) {
            boolean retryable = !(exception instanceof MediaWorkerHttpException httpException)
                    || httpException.isRetryable();

            MediaProcessingFailureResult failureResult =
                    mediaProcessingJobService.handleFailure(
                            mediaJobId,
                            errorMessage,
                            retryable
                    );

            if (failureResult.retryScheduled()) {
                log.warn(
                        "[MEDIA WORKER] Creative render retry scheduled. "
                                + "mediaJobId={}, retry={} of {}, nextAttemptAt={}",
                        mediaJobId,
                        failureResult.retryCount(),
                        mediaRetryProperties.maxRetries(),
                        failureResult.nextAttemptAt()
                );
            } else if (!retryable) {
                log.error(
                        "[MEDIA WORKER] Creative render failed with a deterministic "
                                + "worker request error; automatic retry skipped. "
                                + "mediaJobId={}, sourceContentId={}, candidateIndex={}, error={}",
                        mediaJobId,
                        mediaJob.getSourceContentId(),
                        mediaJob.getCandidateIndex(),
                        errorMessage
                );
            } else {
                log.error(
                        "[MEDIA WORKER] Creative render permanently failed after "
                                + "{} retries. mediaJobId={}, sourceContentId={}, "
                                + "candidateIndex={}, error={}",
                        mediaRetryProperties.maxRetries(),
                        mediaJobId,
                        mediaJob.getSourceContentId(),
                        mediaJob.getCandidateIndex(),
                        errorMessage
                );
            }

                return;
            }
        }

        /*
         * The media job is already COMPLETED. Publication queue creation
         * is downstream bookkeeping and must not re-render on failure.
         */
        try {
            Publication publication =
                    publicationService.createForMediaJob(
                            mediaJobId
                    );

            log.info(
                    "[PUBLICATION] Creative render entered publication queue. "
                            + "mediaJobId={}, publicationId={}, status={}",
                    mediaJobId,
                    publication.getId(),
                    publication.getStatus()
            );

        } catch (Exception exception) {
            String errorMessage =
                    exception.getMessage() != null
                            ? exception.getMessage()
                            : exception.getClass().getSimpleName();

            log.error(
                    "[PUBLICATION] Failed to create publication after "
                            + "creative render completion. "
                            + "mediaJobId={}, sourceContentId={}, candidateKey={}, error={}. "
                            + "Render remains COMPLETED and will not be retried.",
                    mediaJobId,
                    mediaJob.getSourceContentId(),
                    mediaJob.getCandidateKey(),
                    errorMessage,
                    exception
            );
        }
    }

    private void processStandardAssembly(
            MediaProcessingJob mediaJob
    ) {

        Long mediaJobId = mediaJob.getId();

        Long productionJobId =
                mediaProcessingJobService.getProductionJobId(mediaJobId);

        Long scriptId = mediaJob.getScriptId();

        /*
         * =========================================================
         * MEDIA PROCESSING
         * =========================================================
         *
         * Only this section participates in automatic retries.
         */
        Video video;

        try {

            productionJobLogService.info(
                    productionJobId,
                    "Media worker started. "
                            + "mediaJobId=" + mediaJobId
                            + ", scriptId=" + scriptId
            );

            productionJobLogService.info(
                    productionJobId,
                    "Loading media assembly data."
            );

            MediaAssemblyRequest request =
                    mediaAssemblyDataService.load(scriptId);

            productionJobLogService.info(
                    productionJobId,
                    "Media assembly data loaded."
            );

            productionJobLogService.info(
                    productionJobId,
                    "Starting video assembly."
            );

            VideoAssemblyResult result =
                    videoAssemblyEngine.assemble(request);

            productionJobLogService.info(
                    productionJobId,
                    "Video assembly completed. "
                            + "filePath=" + result.filePath()
                            + ", durationSeconds=" + result.durationSeconds()
            );

            video =
                    videoService.saveAssembledVideo(
                            scriptId,
                            result.filePath(),
                            result.durationSeconds()
                    );

            productionJobLogService.info(
                    productionJobId,
                    "Assembled video persisted. "
                            + "videoId=" + video.getId()
            );

            /*
             * IMPORTANT:
             *
             * The media job is now successfully completed.
             * Nothing after this point may cause the media job
             * to be retried.
             */
            mediaProcessingJobService.complete(
                    mediaJobId,
                    result.filePath(),
                    result.durationSeconds()
            );

            productionJobLogService.info(
                    productionJobId,
                    "Media processing completed successfully. "
                            + "mediaJobId=" + mediaJobId
            );

        } catch (Exception exception) {

            String errorMessage =
                    exception.getMessage() != null
                            ? exception.getMessage()
                            : exception.getClass().getSimpleName();

            log.error(
                    "[MEDIA WORKER] Media processing failed. "
                            + "mediaJobId={}, productionJobId={}, error={}",
                    mediaJobId,
                    productionJobId,
                    errorMessage,
                    exception
            );

            MediaProcessingFailureResult failureResult =
                    mediaProcessingJobService.handleFailure(
                            mediaJobId,
                            errorMessage
                    );

            if (failureResult.retryScheduled()) {

                productionJobLogService.warn(
                        productionJobId,
                        "Media processing failed. "
                                + "Automatic retry "
                                + failureResult.retryCount()
                                + " of "
                                + mediaRetryProperties.maxRetries()
                                + " scheduled for "
                                + failureResult.nextAttemptAt()
                                + ". Error: "
                                + errorMessage
                );

            } else {

                productionJobLogService.error(
                        productionJobId,
                        "Media processing permanently failed after "
                                + mediaRetryProperties.maxRetries()
                                + " automatic retries. "
                                + "Error: "
                                + errorMessage
                );

                productionJobTrackingService.fail(
                        productionJobId,
                        errorMessage
                );
            }

            return;
        }

        /*
         * =========================================================
         * DOWNSTREAM PROCESSING
         * =========================================================
         *
         * The media job is already COMPLETED.
         *
         * Exceptions here must NEVER call handleFailure().
         */
        try {

            productionJobTrackingService.updateStage(
                    productionJobId,
                    ProductionStage.QUALITY_CHECK
            );

            productionJobLogService.info(
                    productionJobId,
                    "Stage started: QUALITY_CHECK. "
                            + "videoId=" + video.getId()
            );

            Video evaluatedVideo =
                    videoQualityService.evaluate(video.getId());

            productionJobLogService.info(
                    productionJobId,
                    "QUALITY_CHECK completed. "
                            + "videoId=" + evaluatedVideo.getId()
                            + ", status=" + evaluatedVideo.getStatus()
            );

            if (evaluatedVideo.getStatus() != VideoStatus.PUBLISH_READY) {

                String rejectionMessage =
                        "Video rejected during quality check. "
                                + "videoId=" + evaluatedVideo.getId()
                                + ", qualityScore="
                                + evaluatedVideo.getQualityScore()
                                + ", riskScore="
                                + evaluatedVideo.getRiskScore();

                productionJobLogService.warn(
                        productionJobId,
                        rejectionMessage
                );

                productionJobTrackingService.reject(
                        productionJobId,
                        rejectionMessage
                );

                return;
            }

            productionJobLogService.info(
                    productionJobId,
                    "Video passed quality check and is ready for publication."
            );

            Publication publication =
                    publicationService.createForVideo(
                            evaluatedVideo.getId()
                    );

            productionJobLogService.info(
                    productionJobId,
                    "Publication created/resolved. "
                            + "publicationId=" + publication.getId()
            );

            productionJobTrackingService.complete(
                    productionJobId
            );

            productionJobLogService.info(
                    productionJobId,
                    "Production pipeline completed successfully."
            );

        } catch (Exception exception) {

            String errorMessage =
                    exception.getMessage() != null
                            ? exception.getMessage()
                            : exception.getClass().getSimpleName();

            log.error(
                    "[MEDIA WORKER] Downstream processing failed. "
                            + "mediaJobId={}, productionJobId={}, videoId={}, error={}",
                    mediaJobId,
                    productionJobId,
                    video.getId(),
                    errorMessage,
                    exception
            );

            productionJobLogService.error(
                    productionJobId,
                    "Downstream processing failed after media completion. "
                            + "Media job will not be retried. Error: "
                            + errorMessage
            );

            productionJobTrackingService.fail(
                    productionJobId,
                    errorMessage
            );
        }
    }
}
