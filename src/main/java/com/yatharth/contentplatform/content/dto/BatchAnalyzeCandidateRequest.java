package com.yatharth.contentplatform.content.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;

public record BatchAnalyzeCandidateRequest(

        @NotBlank
        String niche,

        @Min(1)
        @Max(100)
        int limit
) {
}