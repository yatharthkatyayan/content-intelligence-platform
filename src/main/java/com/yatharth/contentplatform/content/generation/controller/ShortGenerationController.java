package com.yatharth.contentplatform.content.generation.controller;

import com.yatharth.contentplatform.content.generation.dto.ShortGenerationRequest;
import com.yatharth.contentplatform.content.generation.service.ShortGenerationService;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.video.media.MediaWorkerResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@Slf4j
@RestController
@RequestMapping("/api/v1/short-generation")
@RequiredArgsConstructor
public class ShortGenerationController {

    private final ShortGenerationService shortGenerationService;

    /**
     * Debug/preview endpoint.
     *
     * Generates narration + visual plan + CreativeRenderRequest,
     * but DOES NOT render a video.
     */
    @PostMapping("/render-request")
    public ResponseEntity<CreativeRenderRequest> generateRenderRequest(
            @RequestBody ShortGenerationRequest request
    ) {

        log.info(
                "[SHORT-GEN-API] POST /render-request received. title={}",
                request != null
                        ? request.title()
                        : null
        );

        CreativeRenderRequest renderRequest =
                shortGenerationService
                        .generateRenderRequest(
                                request
                        );

        log.info(
                "[SHORT-GEN-API] Render request generated. "
                        + "outputName={}, scenes={}",
                renderRequest.outputName(),
                renderRequest.scenes().size()
        );

        return ResponseEntity
                .status(
                        HttpStatus.CREATED
                )
                .body(
                        renderRequest
                );
    }

    /**
     * Full V1.5 generation endpoint.
     *
     * Generates the creative plan and immediately sends it
     * to the media worker.
     */
    @PostMapping("/render")
    public ResponseEntity<MediaWorkerResponse> generateAndRender(
            @RequestBody ShortGenerationRequest request
    ) {

        log.info(
                "[SHORT-GEN-API] POST /render received. title={}",
                request != null
                        ? request.title()
                        : null
        );

        MediaWorkerResponse response =
                shortGenerationService
                        .generateAndRender(
                                request
                        );

        log.info(
                "[SHORT-GEN-API] Video generated. "
                        + "filePath={}, durationSeconds={}",
                response.filePath(),
                response.durationSeconds()
        );

        return ResponseEntity
                .status(
                        HttpStatus.CREATED
                )
                .body(
                        response
                );
    }
}