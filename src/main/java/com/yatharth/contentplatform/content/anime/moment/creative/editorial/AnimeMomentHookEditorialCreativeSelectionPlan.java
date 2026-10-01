package com.yatharth.contentplatform.content.anime.moment.creative.editorial;

import java.util.List;

/**
 * Creative-Director choices made inside an already-authoritative editorial timeline.
 *
 * Story order and scene type are intentionally absent: Phase 5A owns those decisions.
 * The Creative Director may only choose exact source footage/frame timing and framing.
 */
public record AnimeMomentHookEditorialCreativeSelectionPlan(
        List<UnitSelection> units
) {

    public record UnitSelection(
            int order,
            Double sourceStartTimeSeconds,
            Double sourceEndTimeSeconds,
            Double sourceFrameTimeSeconds,
            String framing,
            String rationale
    ) {
    }
}
