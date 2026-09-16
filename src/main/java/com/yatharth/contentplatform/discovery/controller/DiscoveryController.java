package com.yatharth.contentplatform.discovery.controller;

import com.yatharth.contentplatform.discovery.DiscoveredContent;
import com.yatharth.contentplatform.discovery.DiscoveryContext;
import com.yatharth.contentplatform.discovery.DiscoveryService;
import com.yatharth.contentplatform.discovery.dto.DirectYouTubeDiscoveryRequest;
import com.yatharth.contentplatform.discovery.dto.DiscoveryRequest;
import com.yatharth.contentplatform.source.entity.SourceContent;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.Instant;
import java.util.List;
import java.util.Set;

@RestController
@RequestMapping("/api/v1/discovery")
@RequiredArgsConstructor
public class DiscoveryController {

    private final DiscoveryService discoveryService;

    @PostMapping
    public ResponseEntity<List<SourceContent>> discover(
            @Valid @RequestBody DiscoveryRequest request
    ) {

        DiscoveryContext context =
                new DiscoveryContext(
                        request.niche(),
                        request.language(),
                        request.targetCountries(),
                        Instant.now().minusSeconds(
                                24 * 60 * 60
                        ),
                        request.limit(),
                        Set.of()
                );

        return ResponseEntity.ok(
                discoveryService.discover(
                        context
                )
        );
    }

    @PostMapping("/channels/{channelId}")
    public ResponseEntity<List<SourceContent>> discoverForChannel(
            @PathVariable Long channelId,
            @RequestParam(required = false) Integer limit
    ) {
        return ResponseEntity.ok(
                discoveryService.discoverForChannel(
                        channelId,
                        limit
                )
        );
    }

    @PostMapping("/youtube")
    public ResponseEntity<SourceContent> discoverYouTube(
            @Valid @RequestBody DirectYouTubeDiscoveryRequest request
    ) {

        return ResponseEntity.ok(
                discoveryService.discoverYouTubeUrl(
                        request.url(),
                        request.niche()
                )
        );
    }
}