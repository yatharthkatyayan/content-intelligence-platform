package com.yatharth.contentplatform.source.controller;

import com.yatharth.contentplatform.source.dto.SourceSegmentResponse;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/source-content")
@RequiredArgsConstructor
public class SourceSegmentController {

    private final SourceSegmentationService sourceSegmentationService;

    @PostMapping("/{sourceContentId}/segments")
    public ResponseEntity<List<SourceSegmentResponse>> segmentSource(
            @PathVariable Long sourceContentId
    ) {
        List<SourceSegment> segments =
                sourceSegmentationService.segment(sourceContentId);

        return ResponseEntity
                .status(HttpStatus.CREATED)
                .body(
                        segments.stream()
                                .map(SourceSegmentResponse::from)
                                .toList()
                );
    }

    @GetMapping("/{sourceContentId}/segments")
    public List<SourceSegmentResponse> getSegments(
            @PathVariable Long sourceContentId
    ) {
        return sourceSegmentationService
                .getSegments(sourceContentId)
                .stream()
                .map(SourceSegmentResponse::from)
                .toList();
    }
}