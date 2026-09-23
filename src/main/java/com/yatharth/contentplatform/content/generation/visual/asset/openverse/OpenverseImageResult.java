package com.yatharth.contentplatform.content.generation.visual.asset.openverse;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

import java.util.List;
import java.util.Map;

@JsonIgnoreProperties(ignoreUnknown = true)
public record OpenverseImageResult(
        String id,
        String title,
        String creator,
        String creator_url,
        String url,
        String thumbnail,
        String source,
        String provider,
        String license,
        String license_version,
        String license_url,
        String foreign_landing_url,
        Integer width,
        Integer height,
        List<Map<String, Object>> tags
) {
}