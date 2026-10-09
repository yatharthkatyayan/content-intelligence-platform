package com.yatharth.contentplatform.content.moment.render;

import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.source.entity.SourceContent;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.util.List;

@Component
@RequiredArgsConstructor
public class CreativeRenderRequestFactory {

    private final AnimeCreativePlanNormalizer animeCreativePlanNormalizer;

    @Value("${anime.short.narration-playback-rate:1.25}")
    private double animeNarrationPlaybackRate;

    public CreativeRenderRequest create(
            SourceContent sourceContent,
            CreativePlan creativePlan
    ) {
        return createInternal(sourceContent, creativePlan, false);
    }

    public CreativeRenderRequest createPreservingEditorialBoundaries(
            SourceContent sourceContent,
            CreativePlan creativePlan
    ) {
        return createInternal(sourceContent, creativePlan, true);
    }

    private CreativeRenderRequest createInternal(
            SourceContent sourceContent,
            CreativePlan creativePlan,
            boolean preserveEditorialBoundaries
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

        boolean localAnimeSource = isLocalMediaSource(sourceContent.getUrl());

        List<CreativeScene> renderScenes = localAnimeSource
                ? (preserveEditorialBoundaries
                ? animeCreativePlanNormalizer.normalizePreservingEditorialBoundaries(
                        creativePlan.scenes()
                )
                : animeCreativePlanNormalizer.normalize(creativePlan.scenes()))
                : creativePlan.scenes();

        return new CreativeRenderRequest(
                sourceContent.getUrl(),
                renderScenes,
                buildOutputName(sourceContent.getId()),
                "FIT_BLUR",
                localAnimeSource ? "SCENE" : "FIT_BLUR",
                localAnimeSource ? "24000/1001" : "30",
                localAnimeSource ? animeNarrationPlaybackRate : 1.0,
                null,
                null,
                null,
                localAnimeSource ? "PREMIUM_SDR_MAX_RICH" : null,
                localAnimeSource ? "STANDARD_1080" : null
        );
    }

    private boolean isLocalMediaSource(String sourceUrl) {
        return sourceUrl != null
                && sourceUrl.trim().toLowerCase()
                .startsWith("local-media:");
    }

    private String buildOutputName(Long sourceContentId) {
        return "content-" + sourceContentId + "-v1.mp4";
    }
}
