package com.yatharth.contentplatform.content.script.controller;

import com.yatharth.contentplatform.content.script.dto.GenerateScriptRequest;
import com.yatharth.contentplatform.content.script.dto.ScriptResponse;
import com.yatharth.contentplatform.content.script.service.ScriptService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/scripts")
@RequiredArgsConstructor
public class ScriptController {

    private final ScriptService scriptService;

    @PostMapping("/generate")
    public ResponseEntity<ScriptResponse> generateScript(
            @Valid @RequestBody GenerateScriptRequest request
    ) {
        return ResponseEntity
                .status(HttpStatus.CREATED)
                .body(scriptService.generateScript(request.ideaId()));
    }

    @GetMapping("/{scriptId}")
    public ScriptResponse getScript(
            @PathVariable Long scriptId
    ) {
        return scriptService.getScript(scriptId);
    }

    @GetMapping("/idea/{ideaId}")
    public List<ScriptResponse> getScriptsByIdea(
            @PathVariable Long ideaId
    ) {
        return scriptService.getScriptsByIdea(ideaId);
    }
}