package com.yatharth.contentplatform.discovery;

import java.time.Instant;
import java.util.Set;

public record DiscoveryContext(
        String niche,
        String language,
        Set<String> targetCountries,
        Instant publishedAfter,
        int limit,
        Set<String> existingExternalIds
) {
}