package com.yatharth.contentplatform.content.video.media.artifact;

import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class R2RenderedShortStorageTests {

    @Test
    void replacementUploadDoesNotDoubleCountExistingObject() {
        long projected = R2RenderedShortStorage.projectedUsageBytes(
                8_500_000_000L,
                200_000_000L,
                150_000_000L
        );

        assertThat(projected).isEqualTo(8_450_000_000L);
    }

    @Test
    void newUploadAddsIncomingBytesToBucketUsage() {
        long projected = R2RenderedShortStorage.projectedUsageBytes(
                8_500_000_000L,
                0L,
                300_000_000L
        );

        assertThat(projected).isEqualTo(8_800_000_000L);
    }

    @Test
    void absoluteHardLimitRemainsBelowR2FreeStorageTier() {
        assertThat(R2RenderedShortStorage.ABSOLUTE_HARD_LIMIT_BYTES)
                .isEqualTo(9_000_000_000L);
        assertThat(R2RenderedShortStorage.DEFAULT_WARNING_BYTES)
                .isEqualTo(8_000_000_000L);
    }

    @Test
    void configurationCanLowerButNeverRaiseTheHardLimit() {
        assertThat(
                R2RenderedShortStorage.boundedHardLimitBytes(
                        8_500_000_000L
                )
        ).isEqualTo(8_500_000_000L);

        assertThat(
                R2RenderedShortStorage.boundedHardLimitBytes(
                        10_000_000_000L
                )
        ).isEqualTo(9_000_000_000L);
    }
    @Test
    void largeRenderedShortsUseMultipartWithoutChangingSmallFilePath() {
        long cutoff = R2RenderedShortStorage.MULTIPART_RENDER_THRESHOLD_BYTES;
        assertThat(cutoff).isEqualTo(32L * 1024L * 1024L);
        assertThat(R2RenderedShortStorage
                .shouldUseMultipartRenderedShortUpload(cutoff - 1L)).isFalse();
        assertThat(R2RenderedShortStorage
                .shouldUseMultipartRenderedShortUpload(cutoff)).isTrue();
        assertThat(R2RenderedShortStorage
                .shouldUseMultipartRenderedShortUpload(103_734_434L)).isTrue();
    }

}
