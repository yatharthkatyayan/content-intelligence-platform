package com.yatharth.contentplatform.content.generation.visual.quality;

public record VisualAssetReviewInput(
        String assetId,
        String imageUrl,
        String description,
        String provider
) {
}
