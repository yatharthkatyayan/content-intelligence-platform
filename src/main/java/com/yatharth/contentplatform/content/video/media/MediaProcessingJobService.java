package com.yatharth.contentplatform.content.video.media;

import com.yatharth.contentplatform.content.pipeline.ContentProductionJob;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJobRepository;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;

@Service
@RequiredArgsConstructor
public class MediaProcessingJobService {

    private final MediaProcessingJobRepository mediaProcessingJobRepository;
    private final ContentProductionJobRepository productionJobRepository;

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public MediaProcessingJob enqueue(
            Long productionJobId,
            Long scriptId
    ) {

        MediaProcessingJob existing =
                mediaProcessingJobRepository
                        .findByProductionJobId(productionJobId)
                        .orElse(null);

        if (existing != null) {
            return existing;
        }

        ContentProductionJob productionJob =
                productionJobRepository.findById(productionJobId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Production job not found: "
                                                + productionJobId
                                )
                        );

        MediaProcessingJob job = new MediaProcessingJob();

        job.setProductionJob(productionJob);
        job.setScriptId(scriptId);
        job.setStatus(MediaProcessingJobStatus.QUEUED);
        job.setQueuedAt(Instant.now());

        return mediaProcessingJobRepository.saveAndFlush(job);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public MediaProcessingJob claimNext(
            String workerId
    ) {

        MediaProcessingJob job =
                mediaProcessingJobRepository
                        .findNextQueuedForUpdate()
                        .orElse(null);

        if (job == null) {
            return null;
        }

        job.setStatus(
                MediaProcessingJobStatus.PROCESSING
        );

        job.setWorkerId(workerId);
        job.setStartedAt(Instant.now());
        job.setErrorMessage(null);

        return mediaProcessingJobRepository.saveAndFlush(job);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void complete(
            Long mediaJobId,
            String outputFilePath,
            Integer durationSeconds
    ) {

        MediaProcessingJob job =
                mediaProcessingJobRepository.findById(mediaJobId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Media processing job not found: "
                                                + mediaJobId
                                )
                        );

        job.setStatus(
                MediaProcessingJobStatus.COMPLETED
        );

        job.setOutputFilePath(outputFilePath);
        job.setDurationSeconds(durationSeconds);
        job.setCompletedAt(Instant.now());
        job.setErrorMessage(null);

        mediaProcessingJobRepository.save(job);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void fail(
            Long mediaJobId,
            String errorMessage
    ) {

        MediaProcessingJob job =
                mediaProcessingJobRepository.findById(mediaJobId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Media processing job not found: "
                                                + mediaJobId
                                )
                        );

        job.setStatus(
                MediaProcessingJobStatus.FAILED
        );

        job.setErrorMessage(errorMessage);
        job.setCompletedAt(Instant.now());

        mediaProcessingJobRepository.save(job);
    }

    @Transactional(readOnly = true)
    public Long getProductionJobId(Long mediaJobId) {
        return mediaProcessingJobRepository.findProductionJobIdById(mediaJobId)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Media processing job not found: " + mediaJobId
                        )
                );
    }

}