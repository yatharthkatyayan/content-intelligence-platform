package com.yatharth.contentplatform.content.moment.creative;

import java.util.List;

public record CreativePlan(
        Integer estimatedDurationSeconds,
        List<CreativeScene> scenes
) {
}