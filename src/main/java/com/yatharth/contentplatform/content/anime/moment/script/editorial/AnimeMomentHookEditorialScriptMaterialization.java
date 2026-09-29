package com.yatharth.contentplatform.content.anime.moment.script.editorial;

import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;

public record AnimeMomentHookEditorialScriptMaterialization(
        int sourceOrder,
        String candidateKey,
        String sourceFingerprint,
        String contextFingerprint,
        String editorialPackageVersion,
        String scriptVersion,
        String model,
        Integer targetShortSeconds,
        AnimeMomentHookScript script,
        AnimeMomentHookEditorialScriptSubmission editorialScript
) {
}
