package com.yatharth.contentplatform.content.script.dto;

import jakarta.validation.constraints.NotNull;

public record GenerateScriptRequest(
        @NotNull Long ideaId
) {}