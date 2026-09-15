package com.yatharth.contentplatform.content.idea.controller;

import com.yatharth.contentplatform.content.idea.dto.GenerateIdeaRequest;
import com.yatharth.contentplatform.content.idea.dto.IdeaResponse;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.service.ContentIdeaService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/ideas")
@RequiredArgsConstructor
public class ContentIdeaController {

    private final ContentIdeaService ideaService;

    @PostMapping("/generate")
    public ResponseEntity<List<IdeaResponse>> generateIdeas(
            @Valid @RequestBody GenerateIdeaRequest request) {

        List<ContentIdea> ideas =
                ideaService.generateIdeas(request);

        return ResponseEntity.ok(
                ideas.stream()
                        .map(IdeaResponse::from)
                        .toList()
        );
    }

    @PostMapping("/{ideaId}/select")
    public IdeaResponse selectIdea(
            @PathVariable Long ideaId
    ) {
        return ideaService.selectIdea(ideaId);
    }

}