package com.yatharth.contentplatform.content.video.media;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJob;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJobRepository;
import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationOutboxService;
import com.yatharth.contentplatform.content.video.media.artifact.RenderedShortArtifactService;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionSynchronization;
import org.springframework.transaction.support.TransactionSynchronizationManager;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Instant;
import java.util.Comparator;
import java.util.HexFormat;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
@Slf4j
public class MediaProcessingJobService {

    private final MediaProcessingJobRepository mediaProcessingJobRepository;
    private final ContentProductionJobRepository productionJobRepository;
    private final SourceContentRepository sourceContentRepository;
    private final MediaRetryProperties mediaRetryProperties;
    private final ObjectMapper objectMapper;
    private final MediaJobNotificationOutboxService notificationOutboxService;
    private final RenderedShortArtifactService renderedShortArtifactService;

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

        return saveAndNotify(job, null, true);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public MediaProcessingJob enqueueCreative(
            Long sourceContentId,
            String candidateKey,
            Integer candidateIndex,
            CreativeRenderRequest renderRequest
    ) {
        return enqueueCreative(
                sourceContentId,
                candidateKey,
                candidateIndex,
                creativeRenderRevision(renderRequest),
                renderRequest
        );
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public MediaProcessingJob enqueueCreative(
            Long sourceContentId,
            String candidateKey,
            Integer candidateIndex,
            String renderRevision,
            CreativeRenderRequest renderRequest
    ) {

        validateCreativeEnqueueInput(
                sourceContentId,
                candidateKey,
                candidateIndex,
                renderRevision,
                renderRequest
        );

        /*
         * Serialize enqueue decisions per episode/source so concurrent callers
         * cannot create duplicate jobs for the same candidate revision. The
         * database unique index remains the final invariant.
         */
        sourceContentRepository.findByIdForUpdate(sourceContentId)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Source content not found: " + sourceContentId
                        )
                );

        MediaProcessingJob existing =
                findCreativeJobForCandidateRevision(
                        sourceContentId,
                        candidateKey,
                        renderRevision
                );

        if (existing != null) {
            return existing;
        }

        MediaProcessingJob job = new MediaProcessingJob();
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setSourceContentId(sourceContentId);
        job.setCandidateKey(candidateKey);
        job.setRenderRevision(renderRevision);
        job.setCandidateIndex(candidateIndex);
        job.setCreativeRenderRequestJson(
                serializeCreativeRenderRequest(renderRequest)
        );
        job.setStatus(MediaProcessingJobStatus.QUEUED);
        job.setRetryCount(0);
        job.setNextAttemptAt(null);
        job.setQueuedAt(Instant.now());

        return saveAndNotify(job, null, true);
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

        MediaProcessingJobStatus previousStatus = job.getStatus();
        job.setStatus(
                MediaProcessingJobStatus.PROCESSING
        );

        job.setWorkerId(workerId);
        job.setStartedAt(Instant.now());
        job.setNextAttemptAt(null);
        job.setErrorMessage(null);

        return saveAndNotify(job, previousStatus, true);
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

        MediaProcessingJobStatus previousStatus = job.getStatus();
        job.setStatus(
                MediaProcessingJobStatus.COMPLETED
        );

        job.setOutputFilePath(outputFilePath);
        job.setDurationSeconds(durationSeconds);
        job.setCompletedAt(Instant.now());
        job.setNextAttemptAt(null);
        job.setErrorMessage(null);

        MediaProcessingJob completed =
                saveAndNotify(job, previousStatus, false);

        // Artifact access/R2 queueing is downstream of media completion.
        // It MUST NOT roll back the completed DB status and cause the same
        // expensive FFmpeg render to run again.
        if (TransactionSynchronizationManager.isSynchronizationActive()) {
            TransactionSynchronizationManager.registerSynchronization(
                    new TransactionSynchronization() {
                        @Override
                        public void afterCommit() {
                            queueRenderedAccessBestEffort(completed);
                        }
                    }
            );
        } else {
            // Used by isolated unit callers without a Spring transaction.
            queueRenderedAccessBestEffort(completed);
        }
    }

    private void queueRenderedAccessBestEffort(MediaProcessingJob completed) {
        try {
            renderedShortArtifactService.queueForCompletedJob(completed);
        } catch (Exception exception) {
            log.error(
                    "Media job {} is already COMPLETED, but rendered access "
                            + "registration failed independently. "
                            + "Do not retry the render; repair artifact registration.",
                    completed.getId(), exception
            );
        }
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
            MediaProcessingJobStatus previousStatus = job.getStatus();
            job.setStatus(MediaProcessingJobStatus.FAILED);
            job.setNextAttemptAt(null);
            job.setWorkerId(null);
            job.setCompletedAt(Instant.now());
            job.setErrorMessage(errorMessage);
            saveAndNotify(job, previousStatus, false);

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

            MediaProcessingJobStatus previousStatus = job.getStatus();
            job.setStatus(
                    MediaProcessingJobStatus.QUEUED
            );

            job.setRetryCount(nextRetryCount);
            job.setNextAttemptAt(nextAttempt);
            job.setWorkerId(null);
            job.setStartedAt(null);
            job.setCompletedAt(null);
            job.setErrorMessage(errorMessage);

            saveAndNotify(job, previousStatus, false);

            return new MediaProcessingFailureResult(
                    true,
                    nextRetryCount,
                    nextAttempt
            );
        }

        MediaProcessingJobStatus previousStatus = job.getStatus();
        job.setStatus(
                MediaProcessingJobStatus.FAILED
        );

        job.setNextAttemptAt(null);
        job.setCompletedAt(Instant.now());
        job.setErrorMessage(errorMessage);

        saveAndNotify(job, previousStatus, false);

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
    public MediaProcessingJob findCreativeJobForCandidateRevision(
            Long sourceContentId,
            String candidateKey,
            String renderRevision
    ) {
        if (renderRevision == null || renderRevision.isBlank()) {
            return null;
        }

        return mediaProcessingJobRepository
                .findBySourceContentIdAndCandidateKeyAndRenderRevisionAndJobType(
                        sourceContentId,
                        candidateKey,
                        renderRevision,
                        MediaProcessingJobType.CREATIVE_RENDER
                )
                .orElse(null);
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
    public List<MediaProcessingJob> findCurrentCreativeJobsForSource(
            Long sourceContentId
    ) {
        Map<String, MediaProcessingJob> latestByCandidate = new LinkedHashMap<>();

        for (MediaProcessingJob job : findCreativeJobsForSource(sourceContentId)) {
            if (job.getCandidateKey() == null || job.getCandidateKey().isBlank()) {
                continue;
            }

            latestByCandidate.merge(
                    job.getCandidateKey(),
                    job,
                    this::newerCreativeJob
            );
        }

        return latestByCandidate.values().stream()
                .sorted(Comparator
                        .comparing(
                                MediaProcessingJob::getCandidateIndex,
                                Comparator.nullsLast(Comparator.naturalOrder())
                        )
                        .thenComparing(MediaProcessingJob::getCreatedAt, Comparator.nullsLast(Comparator.naturalOrder())))
                .toList();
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
        MediaProcessingJobStatus previousStatus = job.getStatus();
        job.setStatus(MediaProcessingJobStatus.QUEUED);
        job.setRetryCount(0);
        job.setNextAttemptAt(null);
        job.setWorkerId(null);
        job.setStartedAt(null);
        job.setCompletedAt(null);
        job.setOutputFilePath(null);
        job.setDurationSeconds(null);
        job.setErrorMessage(null);

        return saveAndNotify(job, previousStatus, true);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void pauseCreativeJobsForSource(Long sourceContentId) {
        List<MediaProcessingJob> jobs = findCurrentCreativeJobsForSource(sourceContentId);

        for (MediaProcessingJob job : jobs) {
            if (job.getStatus() == MediaProcessingJobStatus.COMPLETED) {
                continue;
            }

            MediaProcessingJobStatus previousStatus = job.getStatus();
            job.setStatus(MediaProcessingJobStatus.PAUSED);
            job.setNextAttemptAt(null);
            job.setWorkerId(null);
            saveAndNotify(job, previousStatus, false);
        }
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void resumeCreativeJobsForSource(Long sourceContentId) {
        List<MediaProcessingJob> jobs = findCurrentCreativeJobsForSource(sourceContentId);

        for (MediaProcessingJob job : jobs) {
            MediaProcessingJobStatus previousStatus = job.getStatus();

            if (previousStatus == MediaProcessingJobStatus.PAUSED) {
                job.setStatus(MediaProcessingJobStatus.QUEUED);
                job.setNextAttemptAt(null);
                job.setWorkerId(null);
                job.setCompletedAt(null);
                saveAndNotify(job, previousStatus, false);
            } else if (previousStatus == MediaProcessingJobStatus.FAILED) {
                // Explicit operator restart gets a fresh bounded retry budget.
                job.setStatus(MediaProcessingJobStatus.QUEUED);
                job.setRetryCount(0);
                job.setNextAttemptAt(null);
                job.setWorkerId(null);
                job.setCompletedAt(null);
                saveAndNotify(job, previousStatus, false);
            }
        }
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
            MediaProcessingJobStatus previousStatus = job.getStatus();
            job.setStatus(MediaProcessingJobStatus.QUEUED);
            job.setNextAttemptAt(null);
            job.setWorkerId(null);
            job.setCompletedAt(null);
            return saveAndNotify(job, previousStatus, true);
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

        MediaProcessingJobStatus previousStatus = job.getStatus();
        job.setRenderRevision(creativeRenderRevision(renderRequest));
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

        return saveAndNotify(job, previousStatus, true);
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
                .findFirstBySourceContentIdAndCandidateKeyAndJobTypeOrderByCreatedAtDesc(
                        sourceContentId,
                        candidateKey,
                        MediaProcessingJobType.CREATIVE_RENDER
                )
                .orElse(null);
    }

    public String creativeRenderRevision(
            CreativeRenderRequest renderRequest
    ) {
        if (renderRequest == null) {
            throw new IllegalArgumentException(
                    "Creative render request is required"
            );
        }

        CreativeRenderRequest fingerprintRequest = new CreativeRenderRequest(
                renderRequest.sourceUrl(),
                renderRequest.scenes(),
                null,
                renderRequest.imageFramingPolicy(),
                renderRequest.videoFramingPolicy(),
                renderRequest.outputFrameRate(),
                renderRequest.narrationPlaybackRate(),
                renderRequest.sourceDialogueWords(),
                renderRequest.videoShotEdits(),
                renderRequest.videoReactionInserts(),
                renderRequest.pictureGrade(),
                renderRequest.renderProfile()
        );

        String material = serializeCreativeRenderRequest(fingerprintRequest);

        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            return HexFormat.of().formatHex(
                    digest.digest(material.getBytes(StandardCharsets.UTF_8))
            );
        } catch (NoSuchAlgorithmException exception) {
            throw new IllegalStateException(
                    "SHA-256 is unavailable",
                    exception
            );
        }
    }

    private MediaProcessingJob newerCreativeJob(
            MediaProcessingJob first,
            MediaProcessingJob second
    ) {
        Instant firstCreated = first.getCreatedAt();
        Instant secondCreated = second.getCreatedAt();

        if (firstCreated == null && secondCreated != null) {
            return second;
        }
        if (secondCreated == null && firstCreated != null) {
            return first;
        }
        if (firstCreated != null && secondCreated != null) {
            int createdComparison = secondCreated.compareTo(firstCreated);
            if (createdComparison > 0) {
                return second;
            }
            if (createdComparison < 0) {
                return first;
            }
        }

        Long firstId = first.getId();
        Long secondId = second.getId();
        if (firstId == null) {
            return second;
        }
        if (secondId == null) {
            return first;
        }
        return secondId > firstId ? second : first;
    }

    private void validateCreativeEnqueueInput(
            Long sourceContentId,
            String candidateKey,
            Integer candidateIndex,
            String renderRevision,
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
        if (renderRevision == null || renderRevision.isBlank()) {
            throw new IllegalArgumentException(
                    "Creative media job requires renderRevision"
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

    private MediaProcessingJob saveAndNotify(
            MediaProcessingJob job,
            MediaProcessingJobStatus previousStatus,
            boolean flush
    ) {
        MediaProcessingJob saved = flush
                ? mediaProcessingJobRepository.saveAndFlush(job)
                : mediaProcessingJobRepository.save(job);

        notificationOutboxService.recordStatusTransition(
                saved,
                previousStatus
        );

        return saved;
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
