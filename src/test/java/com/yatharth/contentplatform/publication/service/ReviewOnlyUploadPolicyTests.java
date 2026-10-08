package com.yatharth.contentplatform.publication.service;

import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class ReviewOnlyUploadPolicyTests {

    @Test
    void oneExplicitPositiveJobIdIsPermitted() {
        assertThat(ReviewOnlyUploadPolicy.permits(36L, 36L)).isTrue();
    }

    @Test
    void everyOtherMediaJobOrMissingTargetIsDenied() {
        assertThat(ReviewOnlyUploadPolicy.permits(36L, 35L)).isFalse();
        assertThat(ReviewOnlyUploadPolicy.permits(36L, 30L)).isFalse();
        assertThat(ReviewOnlyUploadPolicy.permits(36L, null)).isFalse();
        assertThat(ReviewOnlyUploadPolicy.permits(0L, 36L)).isFalse();
        assertThat(ReviewOnlyUploadPolicy.permits(-1L, 36L)).isFalse();
    }
}
