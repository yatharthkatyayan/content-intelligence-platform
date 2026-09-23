package com.yatharth.contentplatform.content.generation.visual.asset;

import java.util.List;

public record VisualAssetCandidate(
        String assetId,
        String url,
        String thumbnailUrl,
        String description,
        List<String> tags,
        List<String> entities,
        String sourceUrl,
        String sourceProvider,
        String creator,
        VisualAssetLicenseType licenseType,
        String licenseName,
        String licenseUrl,
        boolean attributionRequired,
        VisualAssetSourceType sourceType
) {
}