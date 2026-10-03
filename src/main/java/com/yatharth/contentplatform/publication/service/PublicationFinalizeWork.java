package com.yatharth.contentplatform.publication.service;

import java.time.Instant;
import java.util.List;

public record PublicationFinalizeWork(
        Long publicationId,
        String youtubeVideoId,
        String title,
        String description,
        List<String> tags,
        Instant publishAt
) {
}
