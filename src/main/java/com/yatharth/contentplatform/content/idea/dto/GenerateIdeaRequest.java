package com.yatharth.contentplatform.content.idea.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

public record GenerateIdeaRequest(

        @NotNull
        Long candidateId,

        @NotBlank
        String niche
) {
}