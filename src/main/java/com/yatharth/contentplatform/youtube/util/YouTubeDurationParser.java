package com.yatharth.contentplatform.youtube.util;

import java.time.Duration;

public final class YouTubeDurationParser {

    private YouTubeDurationParser() {
    }

    public static Integer parse(String duration) {
        if (duration == null || duration.isBlank()) {
            return null;
        }

        return (int) Duration.parse(duration).getSeconds();
    }
}