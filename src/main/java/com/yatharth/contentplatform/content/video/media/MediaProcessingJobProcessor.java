package com.yatharth.contentplatform.content.video.media;

import com.yatharth.contentplatform.content.pipeline.ContentProductionJob;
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

        try {

            log.info(
                    "[MEDIA QUEUE] Processing. "
                            + "mediaJobId={}, productionJobId={}, scriptId={}",
                    mediaJobId,
                    productionJobId,
                    scriptId
            );

            productionJobLogService.info(
                    productionJobId,
                    "Media processing started. "
                            + "mediaJobId=" + mediaJobId
                            + ", workerId=" + WORKER_ID
            );

            // =========================================================
            // 1. LOAD MEDIA INPUT
            // =========================================================

            MediaAssemblyRequest request =
                    mediaAssemblyDataService.load(scriptId);

            productionJobLogService.info(
                    productionJobId,
                    "Media input loaded. "
                            + "segmentCount=" + request.segments().size()
            );

            log.info(
                    "[MEDIA QUEUE] Media input loaded. "
                            + "mediaJobId={}, segmentCount={}",
                    mediaJobId,
                    request.segments().size()
            );

            // =========================================================
            // 2. MEDIA ASSEMBLY
            // =========================================================

            productionJobLogService.info(
                    productionJobId,
                    "Calling media worker."
            );

            log.info(
                    "[MEDIA QUEUE] Calling media worker. "
                            + "mediaJobId={}",
                    mediaJobId
            );

            VideoAssemblyResult result =
                    videoAssemblyEngine.assemble(request);

            productionJobLogService.info(
                    productionJobId,
                    "Media worker completed. "
                            + "durationSeconds=" + result.durationSeconds()
                            + ", filePath=" + result.filePath()
            );

            log.info(
                    "[MEDIA QUEUE] Media worker completed. "
                            + "mediaJobId={}, durationSeconds={}, filePath={}",
                    mediaJobId,
                    result.durationSeconds(),
                    result.filePath()
            );

            // =========================================================
            // 3. SAVE VIDEO
            // =========================================================

            Video video =
                    videoService.saveAssembledVideo(
                            scriptId,
                            result.filePath(),
                            result.durationSeconds()
                    );

            productionJobLogService.info(
                    productionJobId,
                    "Video saved. "
                            + "videoId=" + video.getId()
                            + ", durationSeconds="
                            + video.getDurationSeconds()
            );

            log.info(
                    "[MEDIA QUEUE] Video saved. "
                            + "mediaJobId={}, videoId={}",
                    mediaJobId,
                    video.getId()
            );

            // =========================================================
            // 4. COMPLETE MEDIA JOB
            // =========================================================

            mediaProcessingJobService.complete(
                    mediaJobId,
                    result.filePath(),
                    result.durationSeconds()
            );

            productionJobLogService.info(
                    productionJobId,
                    "Media processing job completed. "
                            + "mediaJobId=" + mediaJobId
            );

            // =========================================================
            // 5. QUALITY CHECK
            // =========================================================

            productionJobTrackingService.updateStage(
                    productionJobId,
                    ProductionStage.QUALITY_CHECK
            );

            productionJobLogService.info(
                    productionJobId,
                    "Stage started: QUALITY_CHECK. "
                            + "videoId=" + video.getId()
            );

            log.info(
                    "[MEDIA QUEUE] QUALITY_CHECK started. "
                            + "mediaJobId={}, videoId={}",
                    mediaJobId,
                    video.getId()
            );

            Video evaluatedVideo =
                    videoQualityService.evaluate(video.getId());

            productionJobLogService.info(
                    productionJobId,
                    "QUALITY_CHECK completed. "
                            + "qualityScore="
                            + evaluatedVideo.getQualityScore()
                            + ", riskScore="
                            + evaluatedVideo.getRiskScore()
                            + ", status="
                            + evaluatedVideo.getStatus()
            );

            log.info(
                    "[MEDIA QUEUE] QUALITY_CHECK completed. "
                            + "mediaJobId={}, videoId={}, status={}",
                    mediaJobId,
                    evaluatedVideo.getId(),
                    evaluatedVideo.getStatus()
            );

            // =========================================================
            // 6. QUALITY REJECTION
            // =========================================================

            if (evaluatedVideo.getStatus() != VideoStatus.PUBLISH_READY) {

                String rejectionMessage =
                        "Video rejected by quality checks. "
                                + "Quality score="
                                + evaluatedVideo.getQualityScore()
                                + ", risk score="
                                + evaluatedVideo.getRiskScore();

                productionJobLogService.warn(
                        productionJobId,
                        rejectionMessage
                );

                productionJobTrackingService.reject(
                        productionJobId,
                        rejectionMessage
                );

                log.warn(
                        "[MEDIA QUEUE] Video rejected. "
                                + "mediaJobId={}, videoId={}",
                        mediaJobId,
                        evaluatedVideo.getId()
                );

                return;
            }

            // =========================================================
            // 7. PUBLICATION
            // =========================================================

            productionJobLogService.info(
                    productionJobId,
                    "Video approved for publication."
            );

            log.info(
                    "[MEDIA QUEUE] Video approved. "
                            + "mediaJobId={}, videoId={}",
                    mediaJobId,
                    evaluatedVideo.getId()
            );

            Publication publication =
                    publicationService.createForVideo(
                            evaluatedVideo.getId()
                    );

            productionJobLogService.info(
                    productionJobId,
                    "PUBLICATION created. "
                            + "publicationId=" + publication.getId()
            );

            log.info(
                    "[MEDIA QUEUE] Publication created. "
                            + "mediaJobId={}, publicationId={}",
                    mediaJobId,
                    publication.getId()
            );

            // =========================================================
            // 8. COMPLETE PRODUCTION JOB
            // =========================================================

            productionJobTrackingService.complete(
                    productionJobId
            );

            productionJobLogService.info(
                    productionJobId,
                    "Production completed successfully. "
                            + "videoId=" + evaluatedVideo.getId()
                            + ", publicationId=" + publication.getId()
            );

            log.info(
                    "[MEDIA QUEUE] Production completed. "
                            + "mediaJobId={}, productionJobId={}, "
                            + "videoId={}, publicationId={}",
                    mediaJobId,
                    productionJobId,
                    evaluatedVideo.getId(),
                    publication.getId()
            );

        } catch (Exception exception) {

            String errorMessage =
                    exception.getMessage() != null
                            ? exception.getMessage()
                            : exception.getClass().getSimpleName();

            log.error(
                    "[MEDIA QUEUE] FAILED. "
                            + "mediaJobId={}, productionJobId={}, "
                            + "error={}",
                    mediaJobId,
                    productionJobId,
                    errorMessage,
                    exception
            );

            mediaProcessingJobService.fail(
                    mediaJobId,
                    errorMessage
            );

            productionJobLogService.error(
                    productionJobId,
                    "Media processing failed. Error: "
                            + errorMessage
            );

            productionJobTrackingService.fail(
                    productionJobId,
                    errorMessage
            );
        }
    }
}