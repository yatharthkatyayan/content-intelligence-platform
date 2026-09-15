package com.yatharth.contentplatform.ai.client.dto.openai;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

@JsonIgnoreProperties(ignoreUnknown = true)
public record OpenAiContent(
        String type,
        String text
) {
}