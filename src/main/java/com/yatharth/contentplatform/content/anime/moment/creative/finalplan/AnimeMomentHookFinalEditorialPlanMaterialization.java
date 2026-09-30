package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;

public record AnimeMomentHookFinalEditorialPlanMaterialization(
        AnimeMomentHookFinalEditorialPlanResponse persistedPlan,
        AnimeMomentHookStoryPlan storyPlan,
        AnimeMomentHookScript script,
        CreativePlan creativePlan
) {
}
