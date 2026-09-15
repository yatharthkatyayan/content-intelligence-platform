package com.yatharth.contentplatform.ai;

import java.util.Map;

public record AiGenerationRequest(
        String systemPrompt,
        String userPrompt,
        Map<String, Object> responseSchema
) {
}