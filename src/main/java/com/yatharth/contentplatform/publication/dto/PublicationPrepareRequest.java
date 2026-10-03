package com.yatharth.contentplatform.publication.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

import java.time.Instant;
import java.util.List;

public record PublicationPrepareRequest(
        @NotBlank
        @Size(max = 100)
        String title,

        @Size(max = 5000)
        String description,

        @Size(max = 30)
        List<@Size(max = 100) String> tags,

        Instant publishAt
) {
}
