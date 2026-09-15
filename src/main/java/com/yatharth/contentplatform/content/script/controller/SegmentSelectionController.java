package com.yatharth.contentplatform.content.script.controller;

import com.yatharth.contentplatform.content.script.dto.ScriptSourceSegmentResponse;
import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import com.yatharth.contentplatform.content.script.selection.SegmentSelectionService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/scripts")
@RequiredArgsConstructor
public class SegmentSelectionController {

    private final SegmentSelectionService segmentSelectionService;

    @PostMapping("/{scriptId}/select-segments")
    public ResponseEntity<List<ScriptSourceSegmentResponse>>
    selectSegments(@PathVariable Long scriptId) {

        List<ScriptSourceSegment> selections =
                segmentSelectionService.selectSegments(scriptId);

        return ResponseEntity.status(HttpStatus.CREATED)
                .body(
                        selections.stream()
                                .map(ScriptSourceSegmentResponse::from)
                                .toList()
                );
    }

    @GetMapping("/{scriptId}/selected-segments")
    public List<ScriptSourceSegmentResponse> getSelectedSegments(
            @PathVariable Long scriptId
    ) {
        return segmentSelectionService
                .getSelectedSegments(scriptId)
                .stream()
                .map(ScriptSourceSegmentResponse::from)
                .toList();
    }
}