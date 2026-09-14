package com.yatharth.contentplatform.channel.controller;

import com.yatharth.contentplatform.channel.dto.ChannelResponse;
import com.yatharth.contentplatform.channel.dto.CreateChannelRequest;
import com.yatharth.contentplatform.channel.service.ChannelService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/channels")
@RequiredArgsConstructor
public class ChannelController {

    private final ChannelService channelService;

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public ChannelResponse createChannel(
            @Valid @RequestBody CreateChannelRequest request
    ) {
        return channelService.createChannel(request);
    }

    @GetMapping
    public List<ChannelResponse> getAllChannels() {
        return channelService.getAllChannels();
    }

    @GetMapping("/{id}")
    public ChannelResponse getChannel(@PathVariable Long id) {
        return channelService.getChannel(id);
    }
}