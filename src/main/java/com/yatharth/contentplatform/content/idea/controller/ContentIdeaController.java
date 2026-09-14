package com.yatharth.contentplatform.content.idea.controller;

import com.yatharth.contentplatform.content.idea.dto.GenerateIdeaRequest;
import com.yatharth.contentplatform.content.idea.dto.IdeaResponse;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.service.ContentIdeaService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/ideas")
@RequiredArgsConstructor
public class ContentIdeaController {

    private final ContentIdeaService ideaService;

    @PostMapping("/generate")
    public ResponseEntity<IdeaResponse> generateIdea(
            @Valid @RequestBody GenerateIdeaRequest request) {

        ContentIdea idea =
                ideaService.generateIdea(request);

        return ResponseEntity.ok(
                IdeaResponse.from(idea)
        );
    }
}