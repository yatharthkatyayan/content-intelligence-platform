package com.yatharth.contentplatform.ai;

public record AiImageInput(
        String label,
        String mimeType,
        String base64Data
) {
}
