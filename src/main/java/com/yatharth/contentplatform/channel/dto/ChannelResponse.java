package com.yatharth.contentplatform.channel.dto;

import com.yatharth.contentplatform.channel.entity.ContentType;

import java.time.Instant;
import java.util.List;

public record ChannelResponse(
        Long id,
        String name,
        String niche,
        String language,
        List<String> targetCountries,
        ContentType contentType,
        Integer targetDurationSeconds,
        Integer dailyVideoTarget,
        Integer originalityThreshold,
        Integer qualityThreshold,
        Integer riskThreshold,
        Boolean enabled,
        Instant createdAt,
        Instant updatedAt
) {
}