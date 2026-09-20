package com.yatharth.contentplatform.content.pipeline.dto;

import com.yatharth.contentplatform.content.pipeline.ContentProductionJob;
import com.yatharth.contentplatform.content.pipeline.ProductionJobStatus;
import com.yatharth.contentplatform.content.pipeline.ProductionStage;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobResponse;

import java.time.Instant;

public record ProductionJobResponse(
        Long id,
        Long ideaId,
        String ideaTitle,
        ProductionJobStatus status,
        ProductionStage currentStage,
        String errorMessage,
        Integer retryCount,
        Instant startedAt,
        Instant completedAt,
        Instant createdAt,
        Instant updatedAt,
        MediaProcessingJobResponse mediaJob
) {

    public static ProductionJobResponse from(
            ContentProductionJob job,
            MediaProcessingJob mediaJob
    ) {
        return new ProductionJobResponse(
                job.getId(),
                job.getIdea().getId(),
                job.getIdea().getTitle(),
                job.getStatus(),
                job.getCurrentStage(),
                job.getErrorMessage(),
                job.getRetryCount(),
                job.getStartedAt(),
                job.getCompletedAt(),
                job.getCreatedAt(),
                job.getUpdatedAt(),
                mediaJob != null
                        ? MediaProcessingJobResponse.from(mediaJob)
                        : null
        );
    }
}