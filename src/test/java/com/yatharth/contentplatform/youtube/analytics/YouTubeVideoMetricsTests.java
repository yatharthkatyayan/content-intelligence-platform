package com.yatharth.contentplatform.youtube.analytics;

import org.junit.jupiter.api.Test;

import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;

class YouTubeVideoMetricsTests {

    @Test
    void mapsAnalyticsRowAndDefaultsMissingMetricsToZero() {
        YouTubeVideoMetrics metrics =
                YouTubeVideoMetrics.from(
                        Map.of(
                                "engagedViews", 75,
                                "views", 100,
                                "estimatedMinutesWatched", 42.5,
                                "averageViewDuration", 25.5,
                                "averageViewPercentage", 63.2,
                                "likes", 12
                        )
                );

        assertThat(metrics.engagedViews()).isEqualTo(75);
        assertThat(metrics.views()).isEqualTo(100);
        assertThat(metrics.estimatedMinutesWatched())
                .isEqualTo(42.5);
        assertThat(metrics.averageViewDurationSeconds())
                .isEqualTo(25.5);
        assertThat(metrics.averageViewPercentage())
                .isEqualTo(63.2);
        assertThat(metrics.likes()).isEqualTo(12);
        assertThat(metrics.comments()).isZero();
        assertThat(metrics.shares()).isZero();
        assertThat(metrics.subscribersGained()).isZero();
        assertThat(metrics.subscribersLost()).isZero();
    }
}
