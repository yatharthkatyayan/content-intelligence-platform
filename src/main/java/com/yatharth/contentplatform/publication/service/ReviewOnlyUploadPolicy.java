package com.yatharth.contentplatform.publication.service;

/**
 * A narrowly scoped, operator-authorized YouTube REVIEW upload permission.
 *
 * This is independent from the global upload/publication write flag.
 * It can permit one completed media job to be uploaded as an unlisted review
 * copy without permitting publication.finalize or other media/video jobs.
 *
 * Set content.publication.review-only-media-job-id=0 to disable (default).
 * Changing it to a positive media job ID requires an explicit operator action.
 */
public final class ReviewOnlyUploadPolicy {

    private ReviewOnlyUploadPolicy() {
    }

    public static boolean permits(long configuredMediaJobId, Long mediaJobId) {
        return configuredMediaJobId > 0
                && mediaJobId != null
                && mediaJobId == configuredMediaJobId;
    }
}
