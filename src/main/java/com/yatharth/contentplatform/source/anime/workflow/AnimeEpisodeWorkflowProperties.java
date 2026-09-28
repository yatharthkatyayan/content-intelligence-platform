package com.yatharth.contentplatform.source.anime.workflow;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "content.anime.workflow")
public record AnimeEpisodeWorkflowProperties(
        int maxRetries,
        long baseDelaySeconds,
        long maxDelaySeconds,
        long mediaPollSeconds,
        double audioChunkSeconds,
        double audioOverlapSeconds,
        int videoChunkSeconds
) {
}
