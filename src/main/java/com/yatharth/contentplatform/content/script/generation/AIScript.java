package com.yatharth.contentplatform.content.script.generation;

public record AIScript(
        String title,
        String hook,
        String body,
        String callToAction,
        Integer estimatedDurationSeconds
) {
}