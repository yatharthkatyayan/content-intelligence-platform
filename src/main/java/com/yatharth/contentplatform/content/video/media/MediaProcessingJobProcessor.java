package com.yatharth.contentplatform.content.video.media;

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
    private final VideoService videoService;
    private final VideoQualityService videoQualityService;
    private final PublicationService publicationService;
    private final ProductionJobTrackingService productionJobTrackingService;
    private final ProductionJobLogService productionJobLogService;
    private final MediaRetryProperties mediaRetryProperties;

    @Scheduled(fixedDelay = 1000)
    public void processNext() {

        MediaProcessingJob mediaJob =
                mediaProcessingJobService.claimNext(WORKER_ID);

        if (mediaJob == null) {
            return;
        }

        process(mediaJob);
    }

    private void process(MediaProcessingJob mediaJob) {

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