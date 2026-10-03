package com.yatharth.contentplatform.publication.service;

import java.time.Instant;

public record ScheduledPublicationWork(
        Long publicationId,
        String youtubeVideoId,
        Instant publishAt
) {
}
