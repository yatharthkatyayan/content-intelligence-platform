package com.yatharth.contentplatform.discovery.dto;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;

import java.util.Set;

public record DiscoveryRequest(
        @NotBlank
        String niche,

        @NotBlank
        String language,

        @NotEmpty
        Set<String> targetCountries,

        @Min(1)
        int limit
) {
}