package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.moment.CandidateMoment;

public record AnimeMomentHookCandidateDefinition(
        int sourceOrder,
        String candidateKey,
        CandidateMoment candidate,
        AnimeMomentHookStoryPlan storyPlan,
        AnimeMomentHookEditorialPackageSubmission.Candidate editorialCandidate,
        String sourceFingerprint,
        String contextFingerprint,
        String model
) {

    public boolean externalEditorial() {
        return editorialCandidate != null;
    }

    public static AnimeMomentHookCandidateDefinition legacy(
            int sourceOrder,
            CandidateMoment candidate
    ) {
        return new AnimeMomentHookCandidateDefinition(
                sourceOrder,
                null,
                candidate,
                null,
                null,
                null,
                null,
                null
        );
    }
}
