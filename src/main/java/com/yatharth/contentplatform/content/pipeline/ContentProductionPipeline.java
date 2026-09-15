package com.yatharth.contentplatform.content.pipeline;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import com.yatharth.contentplatform.content.script.selection.SegmentSelectionService;
import com.yatharth.contentplatform.content.script.service.ScriptService;
import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;
import com.yatharth.contentplatform.content.video.quality.VideoQualityService;
import com.yatharth.contentplatform.content.video.service.VideoService;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.List;

@Service
@RequiredArgsConstructor
public class ContentProductionPipeline {

    private final ScriptService scriptService;
    private final SourceSegmentationService sourceSegmentationService;
    private final SegmentSelectionService segmentSelectionService;
    private final ContentProductionJobRepository productionJobRepository;
    private final ContentIdeaRepository contentIdeaRepository;
    private final VideoService videoService;
    private final VideoQualityService videoQualityService;

    @Transactional
    public void process(Long ideaId) {

        ContentProductionJob job =
                productionJobRepository
                        .findByIdeaId(ideaId)
                        .orElseGet(() -> createJob(ideaId));

        if (job.getStatus() == ProductionJobStatus.COMPLETED) {
            return;
        }

        job.setStatus(ProductionJobStatus.PROCESSING);
        job.setStartedAt(Instant.now());
        job.setErrorMessage(null);
        job.setRetryCount(job.getRetryCount() + 1);

        productionJobRepository.save(job);

        try {

            /*
             * Stage 1:
             * Generate script.
             */
            job.setCurrentStage(
                    ProductionStage.SCRIPT_GENERATION
            );

            productionJobRepository.save(job);

            Script script =
                    scriptService.generateScriptEntity(ideaId);

            /*
             * Stage 2:
             * Resolve source content.
             */
            ContentIdea idea =
                    script.getIdea();

            Long sourceContentId =
                    idea.getCandidate()
                            .getSourceContent()
                            .getId();

            /*
             * Stage 3:
             * Retrieve transcript and create segments.
             */
            job.setCurrentStage(
                    ProductionStage.TRANSCRIPT_RETRIEVAL
            );

            productionJobRepository.save(job);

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

            /*
             * Stage 4:
             * Select source footage.
             */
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

            /*
             * Stage 5:
             * Assemble video.
             */
            job.setCurrentStage(
                    ProductionStage.VIDEO_ASSEMBLY
            );

            productionJobRepository.save(job);

            Video video =
                    videoService.assemble(
                            script,
                            selectedSegments
                    );

            /*
             * Stage 6:
             * Evaluate quality and risk.
             */
            job.setCurrentStage(
                    ProductionStage.QUALITY_CHECK
            );

            productionJobRepository.save(job);

            Video evaluatedVideo =
                    videoQualityService.evaluate(
                            video.getId()
                    );

            /*
             * Quality rejection is a valid business outcome.
             * It is not a production failure.
             */
            if (evaluatedVideo.getStatus() != VideoStatus.PUBLISH_READY) {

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

            /*
             * Pipeline successfully completed.
             *
             * The final pipeline stage remains QUALITY_CHECK.
             * The resulting video is now PUBLISH_READY.
             */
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

        } catch (Exception exception) {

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

    private ContentProductionJob createJob(
            Long ideaId
    ) {

        ContentIdea idea =
                contentIdeaRepository.findById(ideaId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Content idea not found for id: "
                                                + ideaId
                                )
                        );

        if (idea.getStatus() != IdeaStatus.SELECTED) {
            throw new InvalidOperationException(
                    "A production job can only be created for a selected idea"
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