package com.yatharth.contentplatform.content.pipeline;

import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/content/production")
@RequiredArgsConstructor
public class ContentProductionController {

    private final ContentProductionPipeline contentProductionPipeline;

    @PostMapping("/{ideaId}")
    public ResponseEntity<String> process(
            @PathVariable Long ideaId
    ) {

        contentProductionPipeline.process(ideaId);

        return ResponseEntity.ok(
                "Content production completed for idea: " + ideaId
        );
    }

    @PostMapping("/ideas/{ideaId}/retry")
    public ResponseEntity<Void> retryProduction(
            @PathVariable Long ideaId
    ) {
        contentProductionPipeline.process(ideaId);
        return ResponseEntity.accepted().build();
    }

    @PostMapping("/ideas/{ideaId}/process")
    public ResponseEntity<Void> processIdea(
            @PathVariable Long ideaId
    ) {
        contentProductionPipeline.process(ideaId);
        return ResponseEntity.accepted().build();
    }


}