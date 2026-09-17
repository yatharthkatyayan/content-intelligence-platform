package com.yatharth.contentplatform.content.pipeline;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import com.yatharth.contentplatform.content.script.selection.SegmentSelectionService;
import com.yatharth.contentplatform.content.script.service.ScriptService;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;
import com.yatharth.contentplatform.content.video.quality.VideoQualityService;
import com.yatharth.contentplatform.content.video.service.VideoService;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.service.PublicationService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class ContentProductionPipeline {

    private final ScriptService scriptService;
    private final SourceSegmentationService sourceSegmentationService;
    private final SegmentSelectionService segmentSelectionService;
    private final ContentProductionJobRepository productionJobRepository;
    private final ContentIdeaRepository contentIdeaRepository;
    private final VideoService videoService;
    private final VideoQualityService videoQualityService;
    private final PublicationService publicationService;

    @Transactional
    public void process(Long ideaId) {

        log.info("=================================================");
        log.info("[PIPELINE] STARTED. ideaId={}", ideaId);
        log.info("=================================================");

        ContentProductionJob job =
                productionJobRepository
                        .findByIdeaId(ideaId)
                        .orElseGet(() -> createJob(ideaId));

        if (job.getStatus() == ProductionJobStatus.COMPLETED) {

            log.info(
                    "[PIPELINE] ALREADY COMPLETED. ideaId={}, jobId={}",
                    ideaId,
                    job.getId()
            );

            return;
        }

        job.setStatus(ProductionJobStatus.PROCESSING);
        job.setStartedAt(Instant.now());
        job.setErrorMessage(null);
        job.setRetryCount(job.getRetryCount() + 1);

        productionJobRepository.save(job);

        try {

            // =========================================================
            // 1. SCRIPT GENERATION
            // =========================================================

            log.info(
                    "[PIPELINE] STAGE 1/6 - SCRIPT_GENERATION. ideaId={}",
                    ideaId
            );

            job.setCurrentStage(ProductionStage.SCRIPT_GENERATION);
            productionJobRepository.save(job);

            Script script =
                    scriptService.generateScriptEntity(ideaId);

            log.info(
                    "[PIPELINE] SCRIPT_GENERATION COMPLETED. " +
                            "ideaId={}, scriptId={}, title={}",
                    ideaId,
                    script.getId(),
                    script.getTitle()
            );

            ContentIdea idea = script.getIdea();

            Long sourceContentId =
                    idea.getCandidate()
                            .getSourceContent()
                            .getId();

            log.info(
                    "[PIPELINE] Source content resolved. " +
                            "ideaId={}, sourceContentId={}",
                    ideaId,
                    sourceContentId
            );

            // =========================================================
            // 2. TRANSCRIPT RETRIEVAL
            // =========================================================

            log.info(
                    "[PIPELINE] STAGE 2/6 - TRANSCRIPT_RETRIEVAL. ideaId={}",
                    ideaId
            );

            job.setCurrentStage(
                    ProductionStage.TRANSCRIPT_RETRIEVAL
            );
            productionJobRepository.save(job);

            log.info(
                    "[PIPELINE] TRANSCRIPT_RETRIEVAL COMPLETED. ideaId={}",
                    ideaId
            );

            // =========================================================
            // 3. SEGMENTATION
            // =========================================================

            log.info(
                    "[PIPELINE] STAGE 3/6 - SEGMENTATION. " +
                            "ideaId={}, sourceContentId={}",
                    ideaId,
                    sourceContentId
            );

            job.setCurrentStage(
                    ProductionStage.SEGMENTATION
            );
            productionJobRepository.save(job);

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

            log.info(
                    "[PIPELINE] SEGMENTATION COMPLETED. " +
                            "ideaId={}, sourceContentId={}, segmentCount={}",
                    ideaId,
                    sourceContentId,
                    sourceSegments.size()
            );

            // =========================================================
            // 4. SOURCE SELECTION
            // =========================================================

            log.info(
                    "[PIPELINE] STAGE 4/6 - SOURCE_SELECTION. " +
                            "ideaId={}, scriptId={}",
                    ideaId,
                    script.getId()
            );

            job.setCurrentStage(
                    ProductionStage.SOURCE_SELECTION
            );
            productionJobRepository.save(job);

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

            log.info(
                    "[PIPELINE] SOURCE_SELECTION COMPLETED. " +
                            "ideaId={}, scriptId={}, selectedSegmentCount={}",
                    ideaId,
                    script.getId(),
                    selectedSegments.size()
            );

            // =========================================================
            // 5. VIDEO ASSEMBLY
            // =========================================================

            log.info(
                    "[PIPELINE] STAGE 5/6 - VIDEO_ASSEMBLY. " +
                            "ideaId={}, scriptId={}",
                    ideaId,
                    script.getId()
            );

            job.setCurrentStage(
                    ProductionStage.VIDEO_ASSEMBLY
            );
            productionJobRepository.save(job);

            log.info(
                    "[PIPELINE] Calling media worker. " +
                            "ideaId={}, scriptId={}",
                    ideaId,
                    script.getId()
            );

            Video video =
                    videoService.assemble(
                            script,
                            selectedSegments
                    );

            log.info(
                    "[PIPELINE] MEDIA WORKER / VIDEO ASSEMBLY COMPLETED. " +
                            "ideaId={}, videoId={}, filePath={}, durationSeconds={}",
                    ideaId,
                    video.getId(),
                    video.getFilePath(),
                    video.getDurationSeconds()
            );

            log.info(
                    "[PIPELINE] VIDEO STATUS AFTER ASSEMBLY = {}. " +
                            "videoId={}",
                    video.getStatus(),
                    video.getId()
            );

            // =========================================================
            // 6. QUALITY CHECK
            // =========================================================

            log.info(
                    "[PIPELINE] STAGE 6/6 - QUALITY_CHECK. " +
                            "ideaId={}, videoId={}",
                    ideaId,
                    video.getId()
            );

            job.setCurrentStage(
                    ProductionStage.QUALITY_CHECK
            );
            productionJobRepository.save(job);

            log.info(
                    "[PIPELINE] Calling AI video quality evaluation. " +
                            "ideaId={}, videoId={}",
                    ideaId,
                    video.getId()
            );

            long qualityCheckStart =
                    System.currentTimeMillis();

            Video evaluatedVideo =
                    videoQualityService.evaluate(
                            video.getId()
                    );

            long qualityCheckDuration =
                    System.currentTimeMillis()
                            - qualityCheckStart;

            log.info(
                    "[PIPELINE] AI QUALITY CHECK COMPLETED. " +
                            "ideaId={}, videoId={}, durationMs={}, " +
                            "qualityScore={}, riskScore={}, status={}",
                    ideaId,
                    evaluatedVideo.getId(),
                    qualityCheckDuration,
                    evaluatedVideo.getQualityScore(),
                    evaluatedVideo.getRiskScore(),
                    evaluatedVideo.getStatus()
            );

            // =========================================================
            // QUALITY CHECK REJECTION
            // =========================================================

            if (evaluatedVideo.getStatus()
                    != VideoStatus.PUBLISH_READY) {

                log.warn(
                        "[PIPELINE] VIDEO REJECTED BY QUALITY CHECK. " +
                                "ideaId={}, videoId={}, qualityScore={}, riskScore={}",
                        ideaId,
                        evaluatedVideo.getId(),
                        evaluatedVideo.getQualityScore(),
                        evaluatedVideo.getRiskScore()
                );

                job.setStatus(
                        ProductionJobStatus.REJECTED
                );

                job.setCompletedAt(
                        Instant.now()
                );

                job.setErrorMessage(
                        "Video rejected by quality checks. "
                                + "Quality score="
                                + evaluatedVideo.getQualityScore()
                                + ", risk score="
                                + evaluatedVideo.getRiskScore()
                );

                productionJobRepository.save(job);

                return;
            }

            // =========================================================
            // PUBLICATION CREATION
            // =========================================================

            log.info(
                    "[PIPELINE] VIDEO APPROVED FOR PUBLICATION. " +
                            "ideaId={}, videoId={}, qualityScore={}, riskScore={}",
                    ideaId,
                    evaluatedVideo.getId(),
                    evaluatedVideo.getQualityScore(),
                    evaluatedVideo.getRiskScore()
            );

            log.info(
                    "[PIPELINE] CREATING PUBLICATION. " +
                            "videoId={}",
                    evaluatedVideo.getId()
            );

            Publication publication =
                    publicationService.createForVideo(
                            evaluatedVideo.getId()
                    );

            log.info(
                    "[PIPELINE] PUBLICATION CREATED. " +
                            "publicationId={}, videoId={}, status={}",
                    publication.getId(),
                    evaluatedVideo.getId(),
                    publication.getStatus()
            );

            // =========================================================
            // PIPELINE COMPLETED
            // =========================================================

            job.setCurrentStage(
                    ProductionStage.QUALITY_CHECK
            );

            job.setStatus(
                    ProductionJobStatus.COMPLETED
            );

            job.setCompletedAt(
                    Instant.now()
            );

            productionJobRepository.save(job);

            log.info("=================================================");

            log.info(
                    "[PIPELINE] COMPLETED SUCCESSFULLY. " +
                            "ideaId={}, videoId={}, publicationId={}, " +
                            "qualityScore={}, riskScore={}",
                    ideaId,
                    evaluatedVideo.getId(),
                    publication.getId(),
                    evaluatedVideo.getQualityScore(),
                    evaluatedVideo.getRiskScore()
            );

            log.info("=================================================");

        } catch (Exception exception) {

            log.error(
                    "[PIPELINE] FAILED. " +
                            "ideaId={}, stage={}, error={}",
                    ideaId,
                    job.getCurrentStage(),
                    exception.getMessage(),
                    exception
            );

            job.setStatus(
                    ProductionJobStatus.FAILED
            );

            job.setErrorMessage(
                    exception.getMessage()
            );

            productionJobRepository.save(job);

            throw exception;
        }
    }

    private ContentProductionJob createJob(Long ideaId) {

        ContentIdea idea =
                contentIdeaRepository.findById(ideaId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Content idea not found for id: "
                                                + ideaId
                                )
                        );

        if (idea.getStatus()
                != IdeaStatus.SELECTED) {

            throw new InvalidOperationException(
                    "A production job can only be created "
                            + "for a selected idea"
            );
        }

        ContentProductionJob job =
                new ContentProductionJob();

        job.setIdea(idea);

        job.setStatus(
                ProductionJobStatus.PROCESSING
        );

        job.setCurrentStage(
                ProductionStage.SCRIPT_GENERATION
        );

        job.setRetryCount(0);

        return productionJobRepository.save(job);
    }
}