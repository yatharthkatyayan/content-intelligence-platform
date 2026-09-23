package com.yatharth.contentplatform.content.generation.visual.asset;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

import java.util.List;

@JsonIgnoreProperties(ignoreUnknown = true)
public record VisualAsset(
        String assetId,
        String url,
        String description,
        List<String> tags,
        List<String> entities,
        String sourceUrl,
        String sourceProvider,
        VisualAssetLicenseType licenseType,
        boolean attributionRequired,
        boolean approved
) {
}