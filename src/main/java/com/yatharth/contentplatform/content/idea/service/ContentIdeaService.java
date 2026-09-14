package com.yatharth.contentplatform.content.idea.service;

import com.yatharth.contentplatform.content.entity.CandidateStatus;
import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.idea.dto.GenerateIdeaRequest;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.content.repository.ContentCandidateRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class ContentIdeaService {

    private final ContentCandidateRepository candidateRepository;
    private final ContentIdeaRepository ideaRepository;

    @Transactional
    public ContentIdea generateIdea(GenerateIdeaRequest request) {

        ContentCandidate candidate =
                candidateRepository.findById(request.candidateId())
                        .orElseThrow(() ->
                                new IllegalArgumentException(
                                        "Candidate not found: "
                                                + request.candidateId()
                                )
                        );

        if (candidate.getStatus() != CandidateStatus.SHORTLISTED) {
            throw new IllegalStateException(
                    "Only shortlisted candidates can generate ideas"
            );
        }

        if (ideaRepository.existsByCandidateId(candidate.getId())) {
            throw new IllegalStateException(
                    "Idea already exists for candidate "
                            + candidate.getId()
            );
        }

        var sourceContent = candidate.getSourceContent();

        ContentIdea idea = new ContentIdea();

        idea.setCandidate(candidate);

        idea.setTitle(
                "What " + sourceContent.getTitle() + " Really Means"
        );

        idea.setHook(
                "Everyone is talking about "
                        + sourceContent.getTitle()
                        + ", but here's what actually matters."
        );

        idea.setAngle(
                "Explain the underlying technology and its practical "
                        + "impact for "
                        + request.niche()
        );

        idea.setDescription(
                "Create an original commentary-driven video that "
                        + "explains the topic in a new context rather "
                        + "than reproducing the source content."
        );

        idea.setStatus(IdeaStatus.GENERATED);

        idea.setOriginalityScore(75.0);
        idea.setAudienceFitScore(candidate.getAudienceFitScore());
        idea.setTransformationScore(
                candidate.getTransformationPotentialScore()
        );

        return ideaRepository.save(idea);
    }
}