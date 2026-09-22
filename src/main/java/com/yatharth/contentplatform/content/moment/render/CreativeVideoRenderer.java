package com.yatharth.contentplatform.content.moment.render;

import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.source.entity.SourceContent;

public interface CreativeVideoRenderer {

    CreativeRenderResult render(
            SourceContent sourceContent,
            CreativePlan creativePlan
    );
}