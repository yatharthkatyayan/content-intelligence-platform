package com.yatharth.contentplatform.content.script.dto;

import jakarta.validation.constraints.NotNull;

public record SelectSegmentsRequest(
        @NotNull Long scriptId
) {
}