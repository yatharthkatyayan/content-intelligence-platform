package com.yatharth.contentplatform.content.moment.render;

import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.source.entity.SourceContent;
import org.springframework.stereotype.Component;

@Component
public class CreativeRenderRequestFactory {

    public CreativeRenderRequest create(
            SourceContent sourceContent,
            CreativePlan creativePlan
    ) {

        if (sourceContent == null) {
            throw new IllegalArgumentException(
                    "Source content is required to create a creative render request"
            );
        }

        if (sourceContent.getId() == null) {
            throw new IllegalArgumentException(
                    "Source content must be persisted before creating a creative render request"
            );
        }

        if (sourceContent.getUrl() == null
                || sourceContent.getUrl().isBlank()) {
            throw new IllegalArgumentException(
                    "Source content URL is required to create a creative render request"
            );
        }

        if (creativePlan == null) {
            throw new IllegalArgumentException(
                    "Creative plan is required to create a creative render request"
            );
        }

        if (creativePlan.scenes() == null
                || creativePlan.scenes().isEmpty()) {
            throw new IllegalArgumentException(
                    "Creative plan must contain at least one scene"
            );
        }

        return new CreativeRenderRequest(
                sourceContent.getUrl(),
                creativePlan.scenes(),
                buildOutputName(sourceContent.getId())
        );
    }

    private String buildOutputName(Long sourceContentId) {
        return "content-" + sourceContentId + "-v1.mp4";
    }
}