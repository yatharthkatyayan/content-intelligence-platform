package com.yatharth.contentplatform.ai.client.dto.openai;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

import java.util.List;

@JsonIgnoreProperties(ignoreUnknown = true)
public record OpenAiOutput(
        String type,
        String id,
        String role,
        List<OpenAiContent> content
) {
}