package com.yatharth.contentplatform.discovery;

public record SourceContentDiscoveredEvent(
        Long sourceContentId,
        String niche
) {
}