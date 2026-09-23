package com.yatharth.contentplatform.content.generation.dto;

import java.util.List;

public record ShortGenerationRequest(
        String inputMode,
        String title,
        String topic,
        String goal,
        String audience,
        Integer targetDurationSeconds,
        String script,
        List<String> facts,
        List<ImageAssetRequest> images
) {
    public record ImageAssetRequest(
            String assetId,
            String url,
            String description
    ) {
    }
}