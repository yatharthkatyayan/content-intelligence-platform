package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;

import java.util.List;

public record AnimeMomentHookPlanResponse(

        List<CandidateMoment> candidates,

        CandidateMoment selectedCandidate,

        MomentStoryStrategy strategy,

        AnimeMomentHookStoryPlan storyPlan,

        AnimeMomentHookScript script,

        CreativePlan creativePlan,

        CreativeRenderRequest renderRequest

) {
}
