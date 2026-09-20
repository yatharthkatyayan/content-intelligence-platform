package com.yatharth.contentplatform.content.pipeline;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;

@Service
@RequiredArgsConstructor
public class ProductionJobTrackingService {

    private final ContentProductionJobRepository productionJobRepository;
    private final ContentIdeaRepository contentIdeaRepository;

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public ContentProductionJob start(Long ideaId) {

        ContentProductionJob job =
                productionJobRepository
                        .findByIdeaId(ideaId)
                        .orElseGet(() -> createJob(ideaId));

        if (job.getStatus() == ProductionJobStatus.COMPLETED) {
            return job;
        }

        job.setStatus(ProductionJobStatus.PROCESSING);
        job.setCurrentStage(ProductionStage.SCRIPT_GENERATION);
        job.setStartedAt(Instant.now());
        job.setCompletedAt(null);
        job.setErrorMessage(null);

        Integer retryCount = job.getRetryCount();

        job.setRetryCount(
                retryCount == null
                        ? 1
                        : retryCount + 1
        );

        return productionJobRepository.saveAndFlush(job);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void updateStage(
            Long jobId,
            ProductionStage stage
    ) {

        ContentProductionJob job =
                productionJobRepository
                        .findById(jobId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Production job not found: "
                                                + jobId
                                )
                        );

        job.setCurrentStage(stage);

        productionJobRepository.save(job);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void complete(Long jobId) {

        ContentProductionJob job =
                productionJobRepository
                        .findById(jobId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Production job not found: "
                                                + jobId
                                )
                        );

        job.setStatus(
                ProductionJobStatus.COMPLETED
        );

        job.setCompletedAt(
                Instant.now()
        );

        productionJobRepository.save(job);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void reject(
            Long jobId,
            String errorMessage
    ) {

        ContentProductionJob job =
                productionJobRepository
                        .findById(jobId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Production job not found: "
                                                + jobId
                                )
                        );

        job.setStatus(
                ProductionJobStatus.REJECTED
        );

        job.setErrorMessage(errorMessage);

        job.setCompletedAt(
                Instant.now()
        );

        productionJobRepository.save(job);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void fail(
            Long jobId,
            String errorMessage
    ) {

        ContentProductionJob job =
                productionJobRepository
                        .findById(jobId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Production job not found: "
                                                + jobId
                                )
                        );

        job.setStatus(
                ProductionJobStatus.FAILED
        );

        job.setErrorMessage(errorMessage);

        job.setCompletedAt(
                Instant.now()
        );

        productionJobRepository.save(job);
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

        if (idea.getStatus() != IdeaStatus.SELECTED) {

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