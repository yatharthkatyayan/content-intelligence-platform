package com.yatharth.contentplatform.ai.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ai")
public record AiProperties(
        String apiKey,
        String baseUrl,
        String model
) {
}