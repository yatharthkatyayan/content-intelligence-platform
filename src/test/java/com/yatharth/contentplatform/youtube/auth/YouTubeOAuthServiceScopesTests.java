package com.yatharth.contentplatform.youtube.auth;

import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class YouTubeOAuthServiceScopesTests {

    @Test
    void oauthIsReadOnlyDuringQualityValidation() {
        assertThat(YouTubeOAuthService.requestedScopes())
                .containsExactlyInAnyOrder(
                        "https://www.googleapis.com/auth/youtube.readonly",
                        "https://www.googleapis.com/auth/yt-analytics.readonly"
                )
                .doesNotContain(
                        "https://www.googleapis.com/auth/youtube.upload",
                        "https://www.googleapis.com/auth/youtube.force-ssl"
                );
    }
    @Test
    void oauthStateAcceptsOnlyCurrentNonFutureNonExpiredRequests() {
        java.time.Instant now = java.time.Instant.parse("2026-10-08T09:00:00Z");
        assertThat(YouTubeOAuthService.isAuthorizationStateCurrent(
                now.minusSeconds(100), now
        )).isTrue();
        assertThat(YouTubeOAuthService.isAuthorizationStateCurrent(
                now.minusSeconds(900), now
        )).isFalse();
        assertThat(YouTubeOAuthService.isAuthorizationStateCurrent(
                now.plusSeconds(1), now
        )).isFalse();
        assertThat(YouTubeOAuthService.isAuthorizationStateCurrent(
                null, now
        )).isFalse();
    }

    @Test
    void publishingScopesAreAvailableOnlyWithExplicitOptIn() {
        assertThat(YouTubeOAuthService.requestedScopes(true))
                .containsExactlyInAnyOrder(
                        "https://www.googleapis.com/auth/youtube.readonly",
                        "https://www.googleapis.com/auth/yt-analytics.readonly",
                        "https://www.googleapis.com/auth/youtube.upload",
                        "https://www.googleapis.com/auth/youtube.force-ssl"
                );
    }
}
