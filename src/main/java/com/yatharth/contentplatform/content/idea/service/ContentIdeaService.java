package com.yatharth.contentplatform.content.idea.service;

import com.yatharth.contentplatform.content.entity.CandidateStatus;
import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.idea.dto.GenerateIdeaRequest;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.idea.generation.IdeaGenerationEngine;
import com.yatharth.contentplatform.content.idea.generation.IdeaGenerationResult;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.content.repository.ContentCandidateRepository;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
public class ContentIdeaService {

    private final ContentCandidateRepository candidateRepository;
    private final ContentIdeaRepository ideaRepository;
    private final IdeaGenerationEngine ideaGenerationEngine;

    @Transactional
    public List<ContentIdea> generateIdeas(GenerateIdeaRequest request) {

        ContentCandidate candidate =
                candidateRepository.findById(request.candidateId())
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Candidate not found: "
                                                + request.candidateId()
                                )
                        );

        if (candidate.getStatus() != CandidateStatus.SHORTLISTED) {
            throw new InvalidOperationException(
                    "Only shortlisted candidates can generate ideas"
            );
        }

        IdeaGenerationResult result =
                ideaGenerationEngine.generate(
                        candidate,
                        request.niche()
                );

        List<ContentIdea> ideas = result.ideas()
                .stream()
                .map(generated -> {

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

                    return idea;
                })
                .toList();

        return ideaRepository.saveAll(ideas);
    }
}