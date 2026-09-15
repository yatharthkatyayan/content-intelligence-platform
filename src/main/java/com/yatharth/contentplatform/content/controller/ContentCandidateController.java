package com.yatharth.contentplatform.content.controller;

import com.yatharth.contentplatform.content.dto.AnalyzeCandidateRequest;
import com.yatharth.contentplatform.content.dto.BatchAnalyzeCandidateRequest;
import com.yatharth.contentplatform.content.dto.CandidateResponse;
import com.yatharth.contentplatform.content.entity.CandidateStatus;
import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.service.ContentCandidateService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/candidates")
@RequiredArgsConstructor
public class ContentCandidateController {

    private final ContentCandidateService candidateService;

    @PostMapping("/analyze")
    public ResponseEntity<CandidateResponse> analyze(
            @Valid @RequestBody AnalyzeCandidateRequest request) {

        ContentCandidate candidate = candidateService.analyze(
                request.sourceContentId(),
                request.niche()
        );

        return ResponseEntity.ok(
                CandidateResponse.from(candidate)
        );
    }

    @PostMapping("/{candidateId}/reanalyze")
    public ResponseEntity<CandidateResponse> reanalyze(
            @PathVariable Long candidateId,
            @RequestParam String niche) {

        ContentCandidate candidate =
                candidateService.reanalyze(
                        candidateId,
                        niche
                );

        return ResponseEntity.ok(
                CandidateResponse.from(candidate)
        );
    }

    @GetMapping
    public ResponseEntity<List<CandidateResponse>> getCandidates(
            @RequestParam(required = false) CandidateStatus status) {

        List<ContentCandidate> candidates;

        if (status == null) {
            candidates = candidateService.getAllCandidates();
        } else {
            candidates = candidateService.getCandidatesByStatus(status);
        }

        return ResponseEntity.ok(
                candidates.stream()
                        .map(CandidateResponse::from)
                        .toList()
        );
    }

    @PostMapping("/analyze-batch")
    public ResponseEntity<List<CandidateResponse>> analyzeBatch(
            @Valid @RequestBody BatchAnalyzeCandidateRequest request) {

        List<ContentCandidate> candidates =
                candidateService.analyzeBatch(
                        request.niche(),
                        request.limit()
                );

        return ResponseEntity.ok(
                candidates.stream()
                        .map(CandidateResponse::from)
                        .toList()
        );
    }
}