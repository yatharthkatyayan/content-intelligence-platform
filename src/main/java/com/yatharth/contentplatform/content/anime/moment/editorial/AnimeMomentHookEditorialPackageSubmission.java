package com.yatharth.contentplatform.content.anime.moment.editorial;

import java.util.List;

public record AnimeMomentHookEditorialPackageSubmission(
        String sourceFingerprint,
        String contextFingerprint,
        List<Candidate> candidates
) {

    public record Candidate(
            String candidateKey,
            String title,
            String hook,
            double storyStartSeconds,
            double storyEndSeconds,
            String storySummary,
            String editorialAngle,
            String whyThisWorks,
            Integer targetShortSeconds,
            List<Anchor> anchors,
            List<CompressibleSection> compressibleSections,
            List<String> protectedAnchorKeys
    ) {
    }

    public record Anchor(
            String anchorKey,
            String role,
            double startTimeSeconds,
            double endTimeSeconds,
            String description,
            String importance,
            boolean preserveOriginalAudio,
            boolean mustExperience
    ) {
    }

    public record CompressibleSection(
            String afterAnchorKey,
            String beforeAnchorKey,
            String storyPurpose
    ) {
    }
}
