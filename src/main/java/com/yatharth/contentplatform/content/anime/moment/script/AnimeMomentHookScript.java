package com.yatharth.contentplatform.content.anime.moment.script;

import java.util.List;

public record AnimeMomentHookScript(

        String title,

        String hook,

        List<String> narrationBlocks,

        String engagementClose,

        Integer estimatedNarrationDurationSeconds

) {
}