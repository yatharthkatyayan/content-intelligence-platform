package com.yatharth.contentplatform.content.moment.render;

import com.yatharth.contentplatform.content.moment.creative.CreativeScene;

import java.util.List;

public record CreativeRenderRequest(
        String sourceUrl,
        List<CreativeScene> scenes,
        String outputName
) {
}