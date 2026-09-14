package com.yatharth.contentplatform.channel.service;

import com.yatharth.contentplatform.channel.dto.ChannelResponse;
import com.yatharth.contentplatform.channel.dto.CreateChannelRequest;
import com.yatharth.contentplatform.channel.entity.Channel;
import com.yatharth.contentplatform.channel.repository.ChannelRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
@RequiredArgsConstructor
public class ChannelService {

    private final ChannelRepository channelRepository;

    public ChannelResponse createChannel(CreateChannelRequest request) {

        Channel channel = new Channel();

        channel.setName(request.name());
        channel.setNiche(request.niche());
        channel.setLanguage(request.language());
        channel.setTargetCountries(request.targetCountries());
        channel.setContentType(request.contentType());
        channel.setTargetDurationSeconds(request.targetDurationSeconds());
        channel.setDailyVideoTarget(request.dailyVideoTarget());
        channel.setOriginalityThreshold(request.originalityThreshold());
        channel.setQualityThreshold(request.qualityThreshold());
        channel.setRiskThreshold(request.riskThreshold());
        channel.setEnabled(true);

        Channel saved = channelRepository.save(channel);

        return toResponse(saved);
    }

    public List<ChannelResponse> getAllChannels() {
        return channelRepository.findAll()
                .stream()
                .map(this::toResponse)
                .toList();
    }

    public ChannelResponse getChannel(Long id) {

        Channel channel = channelRepository.findById(id)
                .orElseThrow(() ->
                        new IllegalArgumentException("Channel not found: " + id)
                );

        return toResponse(channel);
    }

    private ChannelResponse toResponse(Channel channel) {

        return new ChannelResponse(
                channel.getId(),
                channel.getName(),
                channel.getNiche(),
                channel.getLanguage(),
                channel.getTargetCountries(),
                channel.getContentType(),
                channel.getTargetDurationSeconds(),
                channel.getDailyVideoTarget(),
                channel.getOriginalityThreshold(),
                channel.getQualityThreshold(),
                channel.getRiskThreshold(),
                channel.getEnabled(),
                channel.getCreatedAt(),
                channel.getUpdatedAt()
        );
    }
}