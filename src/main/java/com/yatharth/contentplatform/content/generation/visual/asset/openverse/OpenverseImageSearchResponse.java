package com.yatharth.contentplatform.content.generation.visual.asset.openverse;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

import java.util.List;

@JsonIgnoreProperties(ignoreUnknown = true)
public record OpenverseImageSearchResponse(
        Integer result_count,
        Integer page_count,
        Integer page_size,
        Integer page,
        List<OpenverseImageResult> results
) {
}