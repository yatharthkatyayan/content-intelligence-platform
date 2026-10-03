package com.yatharth.contentplatform.publication.entity;

public enum PublicationStatus {

    PENDING_UPLOAD,

    UPLOADING,

    YOUTUBE_PROCESSING,

    YOUTUBE_UNLISTED,

    READY_FOR_PUBLISHING,

    APPROVED,

    FINALIZING,

    SCHEDULED,

    PUBLISHED,

    FAILED,

    /*
     * Legacy value retained so historical rows and older API clients
     * remain readable during the publication-queue migration.
     */
    PENDING_APPROVAL
}
