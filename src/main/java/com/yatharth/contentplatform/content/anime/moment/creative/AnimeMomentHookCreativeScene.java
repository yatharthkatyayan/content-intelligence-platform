package com.yatharth.contentplatform.content.anime.moment.creative;

import java.util.List;

public record AnimeMomentHookCreativeScene(
        Integer order,
        String type,
        Integer durationSeconds,
        List<String> sourceWindowIds,
        String scriptTextRef,
        String voiceoverText,
        String captionText,
        Double sourceStartTimeSeconds,
        Double sourceEndTimeSeconds
) {
}
