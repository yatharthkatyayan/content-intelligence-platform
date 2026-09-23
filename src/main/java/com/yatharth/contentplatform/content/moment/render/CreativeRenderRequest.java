package com.yatharth.contentplatform.content.moment.render;

import com.yatharth.contentplatform.content.moment.creative.CreativeScene;

import java.util.List;

public record CreativeRenderRequest(
        String sourceUrl,
        List<CreativeScene> scenes,
        String outputName,
        String imageFramingPolicy,
        String videoFramingPolicy
) {

    public CreativeRenderRequest(
            String sourceUrl,
            List<CreativeScene> scenes,
            String outputName
    ) {
        this(
                sourceUrl,
                scenes,
                outputName,
                "FIT_BLUR",
                "FIT_BLUR"
        );
    }

    public CreativeRenderRequest(
            String sourceUrl,
            List<CreativeScene> scenes,
            String outputName,
            String imageFramingPolicy
    ) {
        this(
                sourceUrl,
                scenes,
                outputName,
                imageFramingPolicy,
                "FIT_BLUR"
        );
    }
}
