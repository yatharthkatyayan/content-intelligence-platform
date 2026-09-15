package com.yatharth.contentplatform.discovery.dto;

import jakarta.validation.constraints.NotBlank;

public record DirectYouTubeDiscoveryRequest(

        @NotBlank
        String url,

        @NotBlank
        String niche
) {}