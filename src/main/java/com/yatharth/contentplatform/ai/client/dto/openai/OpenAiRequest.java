package com.yatharth.contentplatform.ai.client.dto.openai;

import java.util.List;
import java.util.Map;

public record OpenAiRequest(
        String model,
        List<InputMessage> input,
        TextConfiguration text
) {

    public record InputMessage(
            String role,
            String content
    ) {
    }

    public record TextConfiguration(
            Format format
    ) {
    }

    public record Format(
            String type,
            String name,
            Map<String, Object> schema,
            boolean strict
    ) {
    }
}