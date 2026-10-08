package com.yatharth.contentplatform.publication.service;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.time.Instant;

@Service
@RequiredArgsConstructor
@Slf4j
public class PublicationQueueProcessor {

    private final PublicationService publicationService;
    private final YouTubePublicationService youTubePublicationService;

    @Value("${content.publication.youtube-write-enabled:false}")
    private boolean youtubeWriteEnabled;

    @Value("${content.publication.review-only-media-job-id:0}")
    private long reviewOnlyMediaJobId;

    @Scheduled(
            fixedDelayString =
                    "${content.publication.queue.poll-ms:5000}"
    )
    public void processQueue() {
        if (youtubeWriteEnabled) {
            processNextUpload();
            processNextApprovedPublication();
        } else if (reviewOnlyMediaJobId > 0) {
            // Deliberately no processNextApprovedPublication() here.
            // The user, not this worker, handles public visibility.
            processReviewOnlyUpload();
        }
    }

    @Scheduled(
            fixedDelayString =
                    "${content.publication.processing-poll-ms:30000}"
    )
    public void reconcileProcessingUploads() {
        for (ProcessingPublicationWork work :
                publicationService.getProcessingUploads()) {

            try {
                YouTubePublicationService.YouTubeVideoState state =
                        youTubePublicationService
                                .getVideoState(
                                        work.youtubeVideoId()
                                );

                String uploadStatus =
                        state.uploadStatus() == null
                                ? ""
                                : state.uploadStatus().trim();

                if ("processed".equalsIgnoreCase(uploadStatus)) {
                    publicationService.markProcessingReady(
                            work.publicationId(),
                            state.privacyStatus()
                    );

                    log.info(
                            "[PUBLICATION] YouTube processing completed. "
                                    + "publicationId={}, youtubeVideoId={}",
                            work.publicationId(),
                            work.youtubeVideoId()
                    );

                } else if (
                        "failed".equalsIgnoreCase(uploadStatus)
                                || "rejected".equalsIgnoreCase(uploadStatus)
                ) {
                    String reason =
                            state.failureReason() != null
                                    ? state.failureReason()
                                    : state.rejectionReason();

                    publicationService.markProcessingFailed(
                            work.publicationId(),
                            "YouTube processing "
                                    + uploadStatus
                                    + (
                                    reason == null
                                            ? ""
                                            : ": " + reason
                            )
                    );

                    log.error(
                            "[PUBLICATION] YouTube processing failed. "
                                    + "publicationId={}, youtubeVideoId={}, "
                                    + "uploadStatus={}, reason={}",
                            work.publicationId(),
                            work.youtubeVideoId(),
                            uploadStatus,
                            reason
                    );
                }

            } catch (Exception exception) {
                log.warn(
                        "[PUBLICATION] Unable to read YouTube processing state. "
                                + "publicationId={}, youtubeVideoId={}, error={}",
                        work.publicationId(),
                        work.youtubeVideoId(),
                        exception.getMessage()
                );
            }
        }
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
        uploadClaimed(publicationService.claimNextUpload());
    }

    private void processReviewOnlyUpload() {
        uploadClaimed(
                publicationService.claimReviewOnlyUpload(
                        reviewOnlyMediaJobId
                )
        );
    }

    private void uploadClaimed(PublicationUploadWork work) {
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
