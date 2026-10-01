package com.yatharth.contentplatform.content.video.media;

import java.time.Instant;

public record MediaProcessingJobResponse(
        Long id,
        Long scriptId,
        MediaProcessingJobStatus status,
        String workerId,
        Instant queuedAt,
        Instant startedAt,
        Instant completedAt,
        Integer durationSeconds,
        String outputFilePath,
        String errorMessage,
        MediaProcessingJobType jobType,
        Long sourceContentId,
        String candidateKey,
        String renderRevision,
        Integer candidateIndex,
        Integer retryCount,
        Instant nextAttemptAt
) {

    public static MediaProcessingJobResponse from(
            MediaProcessingJob job
    ) {
        return new MediaProcessingJobResponse(
                job.getId(),
                job.getScriptId(),
                job.getStatus(),
                job.getWorkerId(),
                job.getQueuedAt(),
                job.getStartedAt(),
                job.getCompletedAt(),
                job.getDurationSeconds(),
                job.getOutputFilePath(),
                job.getErrorMessage(),
                job.getJobType(),
                job.getSourceContentId(),
                job.getCandidateKey(),
                job.getRenderRevision(),
                job.getCandidateIndex(),
                job.getRetryCount(),
                job.getNextAttemptAt()
        );
    }
}
