package com.yatharth.contentplatform.content.generation.visual.search;

import java.util.List;

public record VisualSearchIntent(
        int beatOrder,
        String narrationText,
        String visualIntent,
        List<String> searchQueries,
        int desiredCandidateCount
) {
}