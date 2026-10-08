package com.yatharth.contentplatform.publication.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import java.time.Instant;

public record PublicationReviewScheduleRequest(
        @NotNull @Positive Long mediaJobId,
        @NotBlank String youtubeVideoId,
        @NotNull Instant publishAt
) {
}
