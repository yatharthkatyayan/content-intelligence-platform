package com.yatharth.contentplatform.content.pipeline;

import java.time.Instant;

public record ProductionJobLogResponse(
        Long id,
        String level,
        String message,
        Instant createdAt
) {

    public static ProductionJobLogResponse from(
            ProductionJobLog log
    ) {
        return new ProductionJobLogResponse(
                log.getId(),
                log.getLevel(),
                log.getMessage(),
                log.getCreatedAt()
        );
    }
}