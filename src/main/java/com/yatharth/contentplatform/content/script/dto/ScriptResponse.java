package com.yatharth.contentplatform.content.script.dto;

import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptStatus;

import java.time.Instant;

public record ScriptResponse(
        Long id,
        Long ideaId,
        String title,
        String hook,
        String body,
        String callToAction,
        Integer estimatedDurationSeconds,
        ScriptStatus status,
        Instant createdAt,
        Instant updatedAt
) {

    public static ScriptResponse from(Script script) {
        return new ScriptResponse(
                script.getId(),
                script.getIdea().getId(),
                script.getTitle(),
                script.getHook(),
                script.getBody(),
                script.getCallToAction(),
                script.getEstimatedDurationSeconds(),
                script.getStatus(),
                script.getCreatedAt(),
                script.getUpdatedAt()
        );
    }
}