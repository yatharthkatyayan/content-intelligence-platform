package com.yatharth.contentplatform.channel.dto;

import com.yatharth.contentplatform.channel.entity.ContentType;
import jakarta.validation.constraints.*;

import java.util.List;

public record CreateChannelRequest(

        @NotBlank
        @Size(max = 100)
        String name,

        @NotBlank
        @Size(max = 200)
        String niche,

        @NotBlank
        @Size(max = 20)
        String language,

        @NotEmpty
        List<@NotBlank String> targetCountries,

        @NotNull
        ContentType contentType,

        @NotNull
        @Min(1)
        Integer targetDurationSeconds,

        @NotNull
        @Min(1)
        Integer dailyVideoTarget,

        @NotNull
        @Min(0)
        @Max(100)
        Integer originalityThreshold,

        @NotNull
        @Min(0)
        @Max(100)
        Integer qualityThreshold,

        @NotNull
        @Min(0)
        @Max(100)
        Integer riskThreshold
) {
}