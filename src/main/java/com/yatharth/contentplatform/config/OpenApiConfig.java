package com.yatharth.contentplatform.config;

import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.info.Info;
import org.springframework.context.annotation.Configuration;

@Configuration
@OpenAPIDefinition(
        info = @Info(
                title = "Content Intelligence & Transformation Platform API",
                version = "v1",
                description = "API for content discovery, analysis, idea generation, production, quality evaluation, and publishing workflows."
        )
)
public class OpenApiConfig {
}