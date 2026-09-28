package com.yatharth.contentplatform.content.video.media;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJob;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJobRepository;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.List;

@Service
@RequiredArgsConstructor
public class MediaProcessingJobService {

    private final MediaProcessingJobRepository mediaProcessingJobRepository;
    private final ContentProductionJobRepository productionJobRepository;
    private final SourceContentRepository sourceContentRepository;
    private final MediaRetryProperties mediaRetryProperties;
    private final ObjectMapper objectMapper;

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
        job.setJobType(MediaProcessingJobType.STANDARD_ASSEMBLY);
        job.setStatus(MediaProcessingJobStatus.QUEUED);
        job.setRetryCount(0);
        job.setNextAttemptAt(null);
        job.setQueuedAt(Instant.now());

        return mediaProcessingJobRepository.saveAndFlush(job);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public MediaProcessingJob enqueueCreative(
            Long sourceContentId,
            String candidateKey,
            Integer candidateIndex,
            CreativeRenderRequest renderRequest
    ) {

        validateCreativeEnqueueInput(
                sourceContentId,
                candidateKey,
                candidateIndex,
                renderRequest
        );

        /*
         * Serialize enqueue decisions per episode/source so concurrent callers
         * cannot create duplicate candidate jobs. The database unique index is
         * still retained as a final invariant.
         */
        sourceContentRepository.findByIdForUpdate(sourceContentId)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Source content not found: " + sourceContentId
                        )
                );

        MediaProcessingJob existing =
                findCreativeJob(
                        sourceContentId,
                        candidateKey
                );

        if (existing != null) {
            return existing;
        }

        MediaProcessingJob job = new MediaProcessingJob();
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setSourceContentId(sourceContentId);
        job.setCandidateKey(candidateKey);
        job.setCandidateIndex(candidateIndex);
        job.setCreativeRenderRequestJson(
                serializeCreativeRenderRequest(renderRequest)
        );
        job.setStatus(MediaProcessingJobStatus.QUEUED);
        job.setRetryCount(0);
        job.setNextAttemptAt(null);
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
        job.setNextAttemptAt(null);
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
        job.setNextAttemptAt(null);
        job.setErrorMessage(null);

        mediaProcessingJobRepository.save(job);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public MediaProcessingFailureResult handleFailure(
            Long mediaJobId,
            String errorMessage
    ) {
        return handleFailure(mediaJobId, errorMessage, true);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public MediaProcessingFailureResult handleFailure(
            Long mediaJobId,
            String errorMessage,
            boolean retryable
    ) {

        MediaProcessingJob job =
                mediaProcessingJobRepository.findById(mediaJobId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Media processing job not found: "
                                                + mediaJobId
                                )
                        );

        if (job.getStatus() == MediaProcessingJobStatus.PAUSED) {
            job.setNextAttemptAt(null);
            job.setWorkerId(null);
            job.setErrorMessage(errorMessage);
            mediaProcessingJobRepository.save(job);

            return new MediaProcessingFailureResult(
                    false,
                    job.getRetryCount() == null ? 0 : job.getRetryCount(),
                    null
            );
        }

        if (!retryable) {
            int retryCount = job.getRetryCount() == null ? 0 : job.getRetryCount();
            job.setStatus(MediaProcessingJobStatus.FAILED);
            job.setNextAttemptAt(null);
            job.setWorkerId(null);
            job.setCompletedAt(Instant.now());
            job.setErrorMessage(errorMessage);
            mediaProcessingJobRepository.save(job);

            return new MediaProcessingFailureResult(
                    false,
                    retryCount,
                    null
            );
        }

        int retryCount =
                job.getRetryCount() == null
                        ? 0
                        : job.getRetryCount();

        if (retryCount < mediaRetryProperties.maxRetries()) {

            int nextRetryCount = retryCount + 1;

            long delaySeconds =
                    mediaRetryProperties.baseDelaySeconds()
                            * (1L << (nextRetryCount - 1));

            Instant nextAttempt =
                    Instant.now()
                            .plusSeconds(delaySeconds);

            job.setStatus(
                    MediaProcessingJobStatus.QUEUED
            );

            job.setRetryCount(nextRetryCount);
            job.setNextAttemptAt(nextAttempt);
            job.setWorkerId(null);
            job.setStartedAt(null);
            job.setCompletedAt(null);
            job.setErrorMessage(errorMessage);

            mediaProcessingJobRepository.save(job);

            return new MediaProcessingFailureResult(
                    true,
                    nextRetryCount,
                    nextAttempt
            );
        }

        job.setStatus(
                MediaProcessingJobStatus.FAILED
        );

        job.setNextAttemptAt(null);
        job.setCompletedAt(Instant.now());
        job.setErrorMessage(errorMessage);

        mediaProcessingJobRepository.save(job);

        return new MediaProcessingFailureResult(
                false,
                retryCount,
                null
        );
    }

    @Transactional(readOnly = true)
    public Long getProductionJobId(Long mediaJobId) {
        return mediaProcessingJobRepository.findProductionJobIdById(mediaJobId)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Production job not found for media job: " + mediaJobId
                        )
                );
    }

    @Transactional(readOnly = true)
    public MediaProcessingJob findCreativeJobForCandidate(
            Long sourceContentId,
            String candidateKey
    ) {
        return findCreativeJob(sourceContentId, candidateKey);
    }

    @Transactional(readOnly = true)
    public List<MediaProcessingJob> findCreativeJobsForSource(
            Long sourceContentId
    ) {
        return mediaProcessingJobRepository
                .findBySourceContentIdAndJobTypeOrderByCandidateIndexAsc(
                        sourceContentId,
                        MediaProcessingJobType.CREATIVE_RENDER
                );
    }


    @Transactional(readOnly = true)
    public List<MediaProcessingJob> findCreativeJobsForSource(
            Long sourceContentId,
            MediaProcessingJobStatus status
    ) {
        List<MediaProcessingJob> jobs = findCreativeJobsForSource(sourceContentId);
        if (status == null) {
            return jobs;
        }
        return jobs.stream()
                .filter(job -> job.getStatus() == status)
                .toList();
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public MediaProcessingJob retryCreativeJob(
            Long sourceContentId,
            Long mediaJobId
    ) {
        MediaProcessingJob job = mediaProcessingJobRepository.findById(mediaJobId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Media processing job not found: " + mediaJobId
                ));

        if (job.getJobType() != MediaProcessingJobType.CREATIVE_RENDER) {
            throw new IllegalArgumentException(
                    "Only creative media jobs can be restarted with this operation"
            );
        }
        if (!sourceContentId.equals(job.getSourceContentId())) {
            throw new IllegalArgumentException(
                    "Media job does not belong to source content: " + sourceContentId
            );
        }
        if (job.getStatus() == MediaProcessingJobStatus.COMPLETED) {
            return job;
        }
        if (job.getStatus() == MediaProcessingJobStatus.PROCESSING) {
            throw new IllegalStateException(
                    "Media processing job is already processing: " + mediaJobId
            );
        }

        // Manual media retry intentionally reuses the exact persisted render request.
        // Use /creative instead when a fresh AI plan is desired.
        job.setStatus(MediaProcessingJobStatus.QUEUED);
        job.setRetryCount(0);
        job.setNextAttemptAt(null);
        job.setWorkerId(null);
        job.setStartedAt(null);
        job.setCompletedAt(null);
        job.setOutputFilePath(null);
        job.setDurationSeconds(null);
        job.setErrorMessage(null);

        return mediaProcessingJobRepository.saveAndFlush(job);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void pauseCreativeJobsForSource(Long sourceContentId) {
        List<MediaProcessingJob> jobs = findCreativeJobsForSource(sourceContentId);

        for (MediaProcessingJob job : jobs) {
            if (job.getStatus() == MediaProcessingJobStatus.COMPLETED) {
                continue;
            }

            job.setStatus(MediaProcessingJobStatus.PAUSED);
            job.setNextAttemptAt(null);
            job.setWorkerId(null);
        }

        mediaProcessingJobRepository.saveAll(jobs);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void resumeCreativeJobsForSource(Long sourceContentId) {
        List<MediaProcessingJob> jobs = findCreativeJobsForSource(sourceContentId);

        for (MediaProcessingJob job : jobs) {
            if (job.getStatus() == MediaProcessingJobStatus.PAUSED) {
                job.setStatus(MediaProcessingJobStatus.QUEUED);
                job.setNextAttemptAt(null);
                job.setWorkerId(null);
                job.setCompletedAt(null);
            } else if (job.getStatus() == MediaProcessingJobStatus.FAILED) {
                // Explicit operator restart gets a fresh bounded retry budget.
                job.setStatus(MediaProcessingJobStatus.QUEUED);
                job.setRetryCount(0);
                job.setNextAttemptAt(null);
                job.setWorkerId(null);
                job.setCompletedAt(null);
            }
        }

        mediaProcessingJobRepository.saveAll(jobs);
    }


    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public MediaProcessingJob resumeCreativeJobIfPaused(Long mediaJobId) {
        MediaProcessingJob job = mediaProcessingJobRepository.findById(mediaJobId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Media processing job not found: " + mediaJobId
                ));

        if (job.getJobType() != MediaProcessingJobType.CREATIVE_RENDER) {
            throw new IllegalArgumentException(
                    "Only creative media jobs can be resumed with this operation"
            );
        }

        if (job.getStatus() == MediaProcessingJobStatus.PAUSED
                && (job.getErrorMessage() == null || job.getErrorMessage().isBlank())) {
            job.setStatus(MediaProcessingJobStatus.QUEUED);
            job.setNextAttemptAt(null);
            job.setWorkerId(null);
            job.setCompletedAt(null);
            return mediaProcessingJobRepository.saveAndFlush(job);
        }

        return job;
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public MediaProcessingJob replaceCreativeRequestAndRequeue(
            Long mediaJobId,
            CreativeRenderRequest renderRequest
    ) {
        MediaProcessingJob job = mediaProcessingJobRepository.findById(mediaJobId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Media processing job not found: " + mediaJobId
                ));

        if (job.getJobType() != MediaProcessingJobType.CREATIVE_RENDER) {
            throw new IllegalArgumentException(
                    "Only creative media jobs can replace their render request"
            );
        }

        job.setCreativeRenderRequestJson(serializeCreativeRenderRequest(renderRequest));
        job.setStatus(MediaProcessingJobStatus.QUEUED);
        job.setRetryCount(0);
        job.setNextAttemptAt(null);
        job.setWorkerId(null);
        job.setStartedAt(null);
        job.setCompletedAt(null);
        job.setOutputFilePath(null);
        job.setDurationSeconds(null);
        job.setErrorMessage(null);

        return mediaProcessingJobRepository.saveAndFlush(job);
    }

    public CreativeRenderRequest deserializeCreativeRenderRequest(
            MediaProcessingJob job
    ) {
        if (job == null
                || job.getJobType() != MediaProcessingJobType.CREATIVE_RENDER) {
            throw new IllegalArgumentException(
                    "Creative media processing job is required"
            );
        }

        if (job.getCreativeRenderRequestJson() == null
                || job.getCreativeRenderRequestJson().isBlank()) {
            throw new IllegalStateException(
                    "Creative media job has no render request payload"
            );
        }

        try {
            return objectMapper.readValue(
                    job.getCreativeRenderRequestJson(),
                    CreativeRenderRequest.class
            );
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to deserialize creative render request for media job "
                            + job.getId(),
                    exception
            );
        }
    }

    private MediaProcessingJob findCreativeJob(
            Long sourceContentId,
            String candidateKey
    ) {
        return mediaProcessingJobRepository
                .findBySourceContentIdAndCandidateKeyAndJobType(
                        sourceContentId,
                        candidateKey,
                        MediaProcessingJobType.CREATIVE_RENDER
                )
                .orElse(null);
    }

    private void validateCreativeEnqueueInput(
            Long sourceContentId,
            String candidateKey,
            Integer candidateIndex,
            CreativeRenderRequest renderRequest
    ) {
        if (sourceContentId == null) {
            throw new IllegalArgumentException(
                    "Creative media job requires sourceContentId"
            );
        }
        if (candidateKey == null || candidateKey.isBlank()) {
            throw new IllegalArgumentException(
                    "Creative media job requires candidateKey"
            );
        }
        if (candidateIndex == null || candidateIndex < 0) {
            throw new IllegalArgumentException(
                    "Creative media job requires a non-negative candidateIndex"
            );
        }
        if (renderRequest == null
                || renderRequest.scenes() == null
                || renderRequest.scenes().isEmpty()) {
            throw new IllegalArgumentException(
                    "Creative media job requires a render request with scenes"
            );
        }
        if (renderRequest.outputName() == null
                || renderRequest.outputName().isBlank()) {
            throw new IllegalArgumentException(
                    "Creative media job requires render outputName"
            );
        }
    }

    private String serializeCreativeRenderRequest(
            CreativeRenderRequest renderRequest
    ) {
        try {
            return objectMapper.writeValueAsString(renderRequest);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to serialize creative render request",
                    exception
            );
        }
    }
}
