package com.yatharth.contentplatform.content.generation.script;

public record NarrationBeat(
        int order,
        String role,
        String text,
        Double estimatedDurationSeconds
) {
}