package com.yatharth.contentplatform.youtube.analytics;

import java.util.Map;

public record YouTubeVideoMetrics(
        long engagedViews,
        long views,
        double estimatedMinutesWatched,
        double averageViewDurationSeconds,
        double averageViewPercentage,
        long likes,
        long comments,
        long shares,
        long subscribersGained,
        long subscribersLost
) {

    public static YouTubeVideoMetrics from(
            Map<String, Object> row
    ) {
        return new YouTubeVideoMetrics(
                longValue(row.get("engagedViews")),
                longValue(row.get("views")),
                doubleValue(row.get("estimatedMinutesWatched")),
                doubleValue(row.get("averageViewDuration")),
                doubleValue(row.get("averageViewPercentage")),
                longValue(row.get("likes")),
                longValue(row.get("comments")),
                longValue(row.get("shares")),
                longValue(row.get("subscribersGained")),
                longValue(row.get("subscribersLost"))
        );
    }

    static long longValue(Object value) {
        if (value instanceof Number number) {
            return number.longValue();
        }
        if (value == null) {
            return 0L;
        }
        return Long.parseLong(value.toString());
    }

    static double doubleValue(Object value) {
        if (value instanceof Number number) {
            return number.doubleValue();
        }
        if (value == null) {
            return 0.0;
        }
        return Double.parseDouble(value.toString());
    }
}
