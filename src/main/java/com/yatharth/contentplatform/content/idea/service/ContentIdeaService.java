package com.yatharth.contentplatform.content.idea.service;

import com.yatharth.contentplatform.content.entity.CandidateStatus;
import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.idea.ContentIdeaSelectedEvent;
import com.yatharth.contentplatform.content.idea.dto.GenerateIdeaRequest;
import com.yatharth.contentplatform.content.idea.dto.IdeaResponse;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.idea.generation.IdeaGenerationEngine;
import com.yatharth.contentplatform.content.idea.generation.IdeaGenerationResult;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.content.repository.ContentCandidateRepository;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import lombok.RequiredArgsConstructor;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
public class ContentIdeaService {

    private final ContentCandidateRepository candidateRepository;
    private final ContentIdeaRepository ideaRepository;
    private final IdeaGenerationEngine ideaGenerationEngine;
    private final AutomaticIdeaSelectionService automaticIdeaSelectionService;
    private final ApplicationEventPublisher eventPublisher;
    private final SourceSegmentationService sourceSegmentationService;

    @Transactional
    public List<ContentIdea> generateIdeas(
            GenerateIdeaRequest request
    ) {
        return generateIdeas(
                request.candidateId(),
                request.niche()
        );
    }

    @Transactional
    public List<ContentIdea> generateIdeas(
            Long candidateId,
            String niche
    ) {
        ContentCandidate candidate =
                candidateRepository.findById(candidateId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Candidate not found: "
                                                + candidateId
                                )
                        );

        if (candidate.getStatus() != CandidateStatus.SHORTLISTED) {
            throw new InvalidOperationException(
                    "Only shortlisted candidates can generate ideas"
            );
        }

        Long sourceContentId =
                candidate.getSourceContent().getId();

        List<SourceSegment> sourceSegments =
                sourceSegmentationService.segment(sourceContentId);

        if (sourceSegments.isEmpty()) {
            throw new InvalidOperationException(
                    "No source segments available for candidate: "
                            + candidateId
            );
        }

        IdeaGenerationResult result =
                ideaGenerationEngine.generate(
                        candidate,
                        sourceSegments,
                        niche
                );

        List<ContentIdea> ideas =
                result.ideas()
                        .stream()
                        .map(generated -> {
                            ContentIdea idea =
                                    new ContentIdea();

                            idea.setCandidate(candidate);
                            idea.setTitle(generated.title());
                            idea.setHook(generated.hook());
                            idea.setAngle(generated.angle());
                            idea.setDescription(
                                    generated.description()
                            );
                            idea.setStatus(
                                    IdeaStatus.GENERATED
                            );
                            idea.setOriginalityScore(
                                    generated.originalityScore()
                            );
                            idea.setAudienceFitScore(
                                    generated.audienceFitScore()
                            );
                            idea.setTransformationScore(
                                    generated.transformationScore()
                            );

                            return idea;
                        })
                        .toList();

        List<ContentIdea> savedIdeas =
                ideaRepository.saveAll(ideas);

        automaticIdeaSelectionService.selectBestIdea(
                candidateId,
                niche,
                savedIdeas
        );
        return savedIdeas;
    }

    @Transactional
    public IdeaResponse selectIdea(Long ideaId) {

        ContentIdea idea =
                ideaRepository.findById(ideaId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Content idea not found with id: "
                                                + ideaId
                                )
                        );

        if (idea.getStatus() == IdeaStatus.REJECTED) {
            throw new InvalidOperationException(
                    "A rejected content idea cannot be selected"
            );
        }

        if (idea.getStatus() == IdeaStatus.SELECTED) {
            throw new InvalidOperationException(
                    "Content idea is already selected"
            );
        }

        idea.setStatus(IdeaStatus.SELECTED);

        ContentIdea savedIdea =
                ideaRepository.save(idea);

        eventPublisher.publishEvent(
                new ContentIdeaSelectedEvent(
                        savedIdea.getId()
                )
        );

        return IdeaResponse.from(savedIdea);
    }
}