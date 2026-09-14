package com.yatharth.contentplatform.content.idea.service;

import com.yatharth.contentplatform.content.entity.CandidateStatus;
import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.idea.dto.GenerateIdeaRequest;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.idea.generation.GeneratedIdea;
import com.yatharth.contentplatform.content.idea.generation.IdeaGenerationEngine;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.content.repository.ContentCandidateRepository;
import com.yatharth.contentplatform.exception.DuplicateResourceException;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class ContentIdeaService {

    private final ContentCandidateRepository candidateRepository;
    private final ContentIdeaRepository ideaRepository;
    private final IdeaGenerationEngine ideaGenerationEngine;

    @Transactional
    public ContentIdea generateIdea(GenerateIdeaRequest request) {

        ContentCandidate candidate =
                candidateRepository.findById(request.candidateId())
                        .orElseThrow(() ->
         new ResourceNotFoundException(
                "Candidate not found: " + request.candidateId()
        )
                        );

        if (candidate.getStatus() != CandidateStatus.SHORTLISTED) {
            throw new InvalidOperationException(
                    "Only shortlisted candidates can generate ideas"
            );
        }

        if (ideaRepository.existsByCandidateId(candidate.getId())) {
            throw new DuplicateResourceException(
                    "Idea already exists for candidate " + candidate.getId()
            );
        }

        GeneratedIdea generated =
                ideaGenerationEngine.generate(
                        candidate,
                        request.niche()
                );

        ContentIdea idea = new ContentIdea();

        idea.setCandidate(candidate);
        idea.setTitle(generated.title());
        idea.setHook(generated.hook());
        idea.setAngle(generated.angle());
        idea.setDescription(generated.description());
        idea.setStatus(IdeaStatus.GENERATED);

        idea.setOriginalityScore(
                generated.originalityScore()
        );

        idea.setAudienceFitScore(
                generated.audienceFitScore()
        );

        idea.setTransformationScore(
                generated.transformationScore()
        );

        return ideaRepository.save(idea);
    }
}