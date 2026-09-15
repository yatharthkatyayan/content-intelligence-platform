package com.yatharth.contentplatform.content.lineage.controller;

import com.yatharth.contentplatform.content.lineage.dto.DiscoveredContentResponse;
import com.yatharth.contentplatform.content.lineage.dto.VideoLineageResponse;
import com.yatharth.contentplatform.content.lineage.service.ContentLineageService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/content")
@RequiredArgsConstructor
public class ContentLineageController {

    private final ContentLineageService contentLineageService;

    @GetMapping("/videos/{videoId}/lineage")
    public ResponseEntity<VideoLineageResponse> getVideoLineage(
            @PathVariable Long videoId
    ) {
        return ResponseEntity.ok(
                contentLineageService.getVideoLineage(videoId)
        );
    }

    @GetMapping("/discovered")
    public ResponseEntity<List<DiscoveredContentResponse>>
    getAllDiscoveredContent() {

        return ResponseEntity.ok(
                contentLineageService.getAllDiscoveredContent()
        );
    }
}