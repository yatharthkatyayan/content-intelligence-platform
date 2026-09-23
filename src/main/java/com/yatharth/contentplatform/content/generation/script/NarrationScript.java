package com.yatharth.contentplatform.content.generation.script;

import java.util.List;

public record NarrationScript(
        String title,
        String hook,
        String ending,
        Integer estimatedDurationSeconds,
        List<NarrationBeat> beats
) {
}