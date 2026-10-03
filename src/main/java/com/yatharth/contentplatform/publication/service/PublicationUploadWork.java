package com.yatharth.contentplatform.publication.service;

public record PublicationUploadWork(
        Long publicationId,
        String filePath,
        String placeholderTitle
) {
}
