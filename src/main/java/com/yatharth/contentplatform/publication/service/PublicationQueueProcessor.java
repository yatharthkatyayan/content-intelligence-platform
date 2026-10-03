package com.yatharth.contentplatform.publication.service;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.time.Instant;

@Service
@RequiredArgsConstructor
@Slf4j
public class PublicationQueueProcessor {

    private final PublicationService publicationService;
    private final YouTubePublicationService youTubePublicationService;

    @Scheduled(
            fixedDelayString =
                    "${content.publication.queue.poll-ms:5000}"
    )
    public void processQueue() {
        processNextUpload();
        processNextApprovedPublication();
    }

    @Scheduled(
            fixedDelayString =
                    "${content.publication.schedule-poll-ms:60000}"
    )
    public void reconcileScheduledPublications() {
        for (ScheduledPublicationWork work :
                publicationService.getScheduledDue(Instant.now())) {

            try {
                String privacyStatus =
                        youTubePublicationService
                                .getPrivacyStatus(
                                        work.youtubeVideoId()
                                );

                if ("public".equalsIgnoreCase(
                        privacyStatus
                )) {
                    publicationService
                            .markScheduledPublished(
                                    work.publicationId()
                            );

                    log.info(
                            "[PUBLICATION] Scheduled video is now public. "
                                    + "publicationId={}, youtubeVideoId={}",
                            work.publicationId(),
                            work.youtubeVideoId()
                    );
                }

            } catch (Exception exception) {
                log.warn(
                        "[PUBLICATION] Unable to reconcile scheduled video. "
                                + "publicationId={}, youtubeVideoId={}, error={}",
                        work.publicationId(),
                        work.youtubeVideoId(),
                        exception.getMessage()
                );
            }
        }
    }

    private void processNextUpload() {
        PublicationUploadWork work =
                publicationService.claimNextUpload();

        if (work == null) {
            return;
        }

        log.info(
                "[PUBLICATION] Uploading unlisted review copy. "
                        + "publicationId={}, filePath={}",
                work.publicationId(),
                work.filePath()
        );

        try {
            YouTubePublicationService.UnlistedUploadResult result =
                    youTubePublicationService
                            .uploadUnlisted(work);

            publicationService.markUploadSucceeded(
                    work.publicationId(),
                    result.youtubeVideoId(),
                    result.youtubeUrl()
            );

            log.info(
                    "[PUBLICATION] Unlisted review copy uploaded. "
                            + "publicationId={}, youtubeVideoId={}",
                    work.publicationId(),
                    result.youtubeVideoId()
            );

        } catch (Exception exception) {
            publicationService.markUploadFailed(
                    work.publicationId(),
                    exception.getMessage()
            );

            log.error(
                    "[PUBLICATION] Unlisted upload failed. "
                            + "publicationId={}, error={}",
                    work.publicationId(),
                    exception.getMessage(),
                    exception
            );
        }
    }

    private void processNextApprovedPublication() {
        PublicationFinalizeWork work =
                publicationService.claimNextFinalization();

        if (work == null) {
            return;
        }

        log.info(
                "[PUBLICATION] Applying approved YouTube metadata. "
                        + "publicationId={}, publishAt={}",
                work.publicationId(),
                work.publishAt()
        );

        try {
            YouTubePublicationService.FinalizeResult result =
                    youTubePublicationService
                            .finalizePublication(work);

            publicationService.markFinalized(
                    work.publicationId(),
                    result.scheduled(),
                    result.privacyStatus()
            );

            log.info(
                    "[PUBLICATION] Approved publication finalized. "
                            + "publicationId={}, scheduled={}, privacyStatus={}",
                    work.publicationId(),
                    result.scheduled(),
                    result.privacyStatus()
            );

        } catch (Exception exception) {
            publicationService.markFinalizationFailed(
                    work.publicationId(),
                    exception.getMessage()
            );

            log.error(
                    "[PUBLICATION] Final publication update failed. "
                            + "publicationId={}, error={}",
                    work.publicationId(),
                    exception.getMessage(),
                    exception
            );
        }
    }
}
