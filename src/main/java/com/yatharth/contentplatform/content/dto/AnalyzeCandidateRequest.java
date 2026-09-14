package com.yatharth.contentplatform.content.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

public record AnalyzeCandidateRequest(
        @NotNull
        Long sourceContentId,

        @NotBlank
        String niche
) {
}