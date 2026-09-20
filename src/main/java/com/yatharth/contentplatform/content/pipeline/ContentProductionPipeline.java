package com.yatharth.contentplatform.content.pipeline;

import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import com.yatharth.contentplatform.content.script.selection.SegmentSelectionService;
import com.yatharth.contentplatform.content.script.service.ScriptService;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobService;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class ContentProductionPipeline {

    private final ScriptService scriptService;
    private final SourceSegmentationService sourceSegmentationService;
    private final SegmentSelectionService segmentSelectionService;
    private final MediaProcessingJobService mediaProcessingJobService;

    private final ProductionJobTrackingService productionJobTrackingService;
    private final ProductionJobLogService productionJobLogService;

    public void process(Long ideaId) {

        log.info("=================================================");
        log.info("[PIPELINE] STARTED. ideaId={}", ideaId);
        log.info("=================================================");

        ContentProductionJob job =
                productionJobTrackingService.start(ideaId);

        Long jobId = job.getId();

        if (job.getStatus() == ProductionJobStatus.COMPLETED) {

            log.info(
                    "[PIPELINE] ALREADY COMPLETED. ideaId={}, jobId={}",
                    ideaId,
                    jobId
            );

            productionJobLogService.info(
                    jobId,
                    "Production already completed. No processing required."
            );

            return;
        }

        productionJobLogService.info(
                jobId,
                "Production started. Attempt #"
                        + job.getRetryCount()
        );

        try {

            // =========================================================
            // 1. SCRIPT GENERATION
            // =========================================================

            updateStage(
                    jobId,
                    ProductionStage.SCRIPT_GENERATION
            );

            productionJobLogService.info(
                    jobId,
                    "Stage started: SCRIPT_GENERATION"
            );

            log.info(
                    "[PIPELINE] STAGE 1/5 - SCRIPT_GENERATION. ideaId={}",
                    ideaId
            );

            Script script =
                    scriptService.generateScriptEntity(ideaId);

            log.info(
                    "[PIPELINE] SCRIPT_GENERATION COMPLETED. "
                            + "ideaId={}, scriptId={}, title={}",
                    ideaId,
                    script.getId(),
                    script.getTitle()
            );

            productionJobLogService.info(
                    jobId,
                    "SCRIPT_GENERATION completed. "
                            + "scriptId=" + script.getId()
                            + ", title=" + script.getTitle()
            );

            Long sourceContentId =
                    script.getIdea()
                            .getCandidate()
                            .getSourceContent()
                            .getId();

            productionJobLogService.info(
                    jobId,
                    "Source content resolved. sourceContentId="
                            + sourceContentId
            );

            // =========================================================
            // 2. TRANSCRIPT RETRIEVAL
            // =========================================================

            updateStage(
                    jobId,
                    ProductionStage.TRANSCRIPT_RETRIEVAL
            );

            productionJobLogService.info(
                    jobId,
                    "Stage started: TRANSCRIPT_RETRIEVAL"
            );

            log.info(
                    "[PIPELINE] STAGE 2/5 - TRANSCRIPT_RETRIEVAL. ideaId={}",
                    ideaId
            );

            /*
             * Transcript retrieval is currently represented as a
             * pipeline stage but has no actual processing yet.
             */

            productionJobLogService.info(
                    jobId,
                    "TRANSCRIPT_RETRIEVAL completed."
            );

            // =========================================================
            // 3. SEGMENTATION
            // =========================================================

            updateStage(
                    jobId,
                    ProductionStage.SEGMENTATION
            );

            productionJobLogService.info(
                    jobId,
                    "Stage started: SEGMENTATION. "
                            + "sourceContentId=" + sourceContentId
            );

            log.info(
                    "[PIPELINE] STAGE 3/5 - SEGMENTATION. "
                            + "ideaId={}, sourceContentId={}",
                    ideaId,
                    sourceContentId
            );

            List<SourceSegment> sourceSegments =
                    sourceSegmentationService.segment(
                            sourceContentId
                    );

            if (sourceSegments.isEmpty()) {

                throw new InvalidOperationException(
                        "No source segments were created for source content: "
                                + sourceContentId
                );
            }

            productionJobLogService.info(
                    jobId,
                    "SEGMENTATION completed. segmentCount="
                            + sourceSegments.size()
            );

            log.info(
                    "[PIPELINE] SEGMENTATION COMPLETED. "
                            + "ideaId={}, sourceContentId={}, segmentCount={}",
                    ideaId,
                    sourceContentId,
                    sourceSegments.size()
            );

            // =========================================================
            // 4. SOURCE SELECTION
            // =========================================================

            updateStage(
                    jobId,
                    ProductionStage.SOURCE_SELECTION
            );

            productionJobLogService.info(
                    jobId,
                    "Stage started: SOURCE_SELECTION. "
                            + "scriptId=" + script.getId()
            );

            log.info(
                    "[PIPELINE] STAGE 4/5 - SOURCE_SELECTION. "
                            + "ideaId={}, scriptId={}",
                    ideaId,
                    script.getId()
            );

            List<ScriptSourceSegment> selectedSegments =
                    segmentSelectionService.selectSegments(
                            script.getId()
                    );

            if (selectedSegments.isEmpty()) {

                throw new InvalidOperationException(
                        "No source segments were selected for script: "
                                + script.getId()
                );
            }

            productionJobLogService.info(
                    jobId,
                    "SOURCE_SELECTION completed. "
                            + "selectedSegmentCount="
                            + selectedSegments.size()
            );

            log.info(
                    "[PIPELINE] SOURCE_SELECTION COMPLETED. "
                            + "ideaId={}, scriptId={}, selectedSegmentCount={}",
                    ideaId,
                    script.getId(),
                    selectedSegments.size()
            );

            // =========================================================
            // 5. VIDEO ASSEMBLY - QUEUE
            // =========================================================

            updateStage(
                    jobId,
                    ProductionStage.VIDEO_ASSEMBLY
            );

            productionJobLogService.info(
                    jobId,
                    "Stage started: VIDEO_ASSEMBLY. "
                            + "scriptId=" + script.getId()
            );

            log.info(
                    "[PIPELINE] STAGE 5/5 - VIDEO_ASSEMBLY QUEUE. "
                            + "ideaId={}, scriptId={}",
                    ideaId,
                    script.getId()
            );

            MediaProcessingJob mediaJob =
                    mediaProcessingJobService.enqueue(
                            jobId,
                            script.getId()
                    );

            productionJobLogService.info(
                    jobId,
                    "Media processing job queued. "
                            + "mediaJobId=" + mediaJob.getId()
            );

            log.info(
                    "[PIPELINE] MEDIA JOB QUEUED. "
                            + "ideaId={}, productionJobId={}, "
                            + "mediaJobId={}, scriptId={}",
                    ideaId,
                    jobId,
                    mediaJob.getId(),
                    script.getId()
            );

            productionJobLogService.info(
                    jobId,
                    "Production pipeline handed off to media queue. "
                            + "mediaJobId=" + mediaJob.getId()
            );

            /*
             * The asynchronous MediaProcessingJobProcessor now owns:
             *
             * VIDEO_ASSEMBLY
             * QUALITY_CHECK
             * PUBLICATION
             * production completion/rejection/failure
             *
             * Therefore the pipeline must NOT complete the
             * production job here.
             */

            return;

        } catch (Exception exception) {

            String errorMessage =
                    exception.getMessage() != null
                            ? exception.getMessage()
                            : exception.getClass().getSimpleName();

            log.error(
                    "[PIPELINE] FAILED. ideaId={}, jobId={}, error={}",
                    ideaId,
                    jobId,
                    errorMessage,
                    exception
            );

            productionJobLogService.error(
                    jobId,
                    "Production pipeline failed. Error: "
                            + errorMessage
            );

            productionJobTrackingService.fail(
                    jobId,
                    errorMessage
            );

            throw exception;
        }
    }

    private void updateStage(
            Long jobId,
            ProductionStage stage
    ) {
        productionJobTrackingService.updateStage(
                jobId,
                stage
        );
    }
}