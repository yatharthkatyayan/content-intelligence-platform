package com.yatharth.contentplatform.source.anime.intelligence;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "content.anime.intelligence")
public record AnimeEpisodeIntelligenceProperties(
        String analysisVersion,
        String processingMode,
        AnimeEpisodeIntelligenceProvider provider,
        String externalModel
) {

    public AnimeEpisodeIntelligenceProvider providerOrDefault() {
        return provider == null
                ? AnimeEpisodeIntelligenceProvider.GEMINI
                : provider;
    }
}