package com.yatharth.contentplatform.publication.service;

public record PublicationUploadWork(
        Long publicationId,
        String filePath,
        String placeholderTitle,
        Long mediaJobId
) {
    // Existing full-publication tests and callers may use the three-field form.
    public PublicationUploadWork(
            Long publicationId,
            String filePath,
            String placeholderTitle
    ) {
        this(publicationId, filePath, placeholderTitle, null);
    }
}
