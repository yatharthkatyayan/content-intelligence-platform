package com.yatharth.contentplatform.content.idea.service;

import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.entity.CandidateStatus;
import com.yatharth.contentplatform.content.idea.ContentIdeaSelectedEvent;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.content.idea.selection.IdeaSelectionEngine;
import com.yatharth.contentplatform.content.idea.selection.IdeaSelectionResult;
import com.yatharth.contentplatform.content.repository.ContentCandidateRepository;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class AutomaticIdeaSelectionService {

    private final ContentCandidateRepository candidateRepository;
    private final ContentIdeaRepository ideaRepository;
    private final IdeaSelectionEngine ideaSelectionEngine;
    private final SourceSegmentationService sourceSegmentationService;
    private final ApplicationEventPublisher eventPublisher;

    @Transactional
    public ContentIdea selectBestIdea(
            Long candidateId,
            String niche,
            List<ContentIdea> ideas
    ){
        ContentCandidate candidate =
                candidateRepository.findById(candidateId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Candidate not found: " + candidateId
                                ));

        if (candidate.getStatus() != CandidateStatus.SHORTLISTED) {
            throw new InvalidOperationException(
                    "Only shortlisted candidates can select an idea"
            );
        }

        if (ideas == null || ideas.isEmpty()) {
            throw new ResourceNotFoundException(
                    "No generated ideas supplied for candidate: " + candidateId
            );
        }

        List<ContentIdea> generatedIdeas =
                ideas.stream()
                        .filter(idea ->
                                idea.getStatus() == IdeaStatus.GENERATED)
                        .toList();

        if (generatedIdeas.isEmpty()) {
            throw new ResourceNotFoundException(
                    "No generated ideas found for candidate: " + candidateId
            );
        }

        Long sourceContentId =
                candidate.getSourceContent().getId();

        List<SourceSegment> sourceSegments =
                sourceSegmentationService.segment(sourceContentId);

        if (sourceSegments.isEmpty()) {
            throw new InvalidOperationException(
                    "No source segments available for AI idea selection"
            );
        }

        log.info(
                "[AI IDEA SELECTION] Selecting idea. candidateId={}, ideaCount={}, sourceContentId={}, segmentCount={}",
                candidateId,
                generatedIdeas.size(),
                sourceContentId,
                sourceSegments.size()
        );

        IdeaSelectionResult result =
                ideaSelectionEngine.select(
                        candidate,
                        generatedIdeas,
                        sourceSegments,
                        niche
                );

        ContentIdea selectedIdea =
                generatedIdeas.stream()
                        .filter(idea ->
                                idea.getId().equals(result.selectedIdeaId()))
                        .findFirst()
                        .orElseThrow(() ->
                                new InvalidOperationException(
                                        "AI selected an invalid idea: "
                                                + result.selectedIdeaId()
                                ));

        selectedIdea.setStatus(IdeaStatus.SELECTED);

        ContentIdea savedIdea =
                ideaRepository.save(selectedIdea);

        log.info(
                "[AI IDEA SELECTION] Idea selected. candidateId={}, selectedIdeaId={}, title={}",
                candidateId,
                savedIdea.getId(),
                savedIdea.getTitle()
        );

        eventPublisher.publishEvent(
                new ContentIdeaSelectedEvent(savedIdea.getId())
        );

        return savedIdea;
    }
}