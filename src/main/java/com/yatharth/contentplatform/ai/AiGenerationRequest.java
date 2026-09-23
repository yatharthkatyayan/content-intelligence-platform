package com.yatharth.contentplatform.ai;

import java.util.List;
import java.util.Map;

public record AiGenerationRequest(
        String systemPrompt,
        String userPrompt,
        Map<String, Object> responseSchema,
        List<AiImageInput> imageInputs
) {

    public AiGenerationRequest(
            String systemPrompt,
            String userPrompt,
            Map<String, Object> responseSchema
    ) {
        this(
                systemPrompt,
                userPrompt,
                responseSchema,
                List.of()
        );
    }

    public AiGenerationRequest {
        imageInputs = imageInputs == null
                ? List.of()
                : List.copyOf(imageInputs);
    }
}
