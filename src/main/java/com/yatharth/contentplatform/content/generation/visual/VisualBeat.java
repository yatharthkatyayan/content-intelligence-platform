package com.yatharth.contentplatform.content.generation.visual;

public record VisualBeat(
        int order,
        String narrationText,
        String visualIntent,
        String selectedImageAssetId,
        String selectedImageUrl,
        String selectedImageDescription,
        Double estimatedDurationSeconds
) {
}