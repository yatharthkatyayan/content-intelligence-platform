package com.yatharth.contentplatform.content.idea.service;

import com.yatharth.contentplatform.content.idea.ContentIdeaSelectedEvent;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Comparator;
import java.util.List;

@Service
@RequiredArgsConstructor
public class AutomaticIdeaSelectionService {

    private final ContentIdeaRepository ideaRepository;
    private final ApplicationEventPublisher eventPublisher;

    @Transactional
    public ContentIdea selectBestIdea(Long candidateId) {

        List<ContentIdea> ideas =
                ideaRepository
                        .findByCandidateIdOrderByOriginalityScoreDesc(
                                candidateId
                        );

        if (ideas.isEmpty()) {
            throw new ResourceNotFoundException(
                    "No generated ideas found for candidate: "
                            + candidateId
            );
        }

        ContentIdea bestIdea =
                ideas.stream()
                        .filter(idea ->
                                idea.getStatus() == IdeaStatus.GENERATED
                        )
                        .max(
                                Comparator.comparingDouble(
                                        this::calculateIdeaScore
                                )
                        )
                        .orElseThrow(() ->
                                new InvalidOperationException(
                                        "No generated idea is available "
                                                + "for candidate: "
                                                + candidateId
                                )
                        );

        bestIdea.setStatus(IdeaStatus.SELECTED);

        ContentIdea savedIdea =
                ideaRepository.save(bestIdea);

        eventPublisher.publishEvent(
                new ContentIdeaSelectedEvent(
                        savedIdea.getId()
                )
        );

        return savedIdea;
    }

    private double calculateIdeaScore(ContentIdea idea) {

        double originality =
                valueOrZero(idea.getOriginalityScore());

        double audienceFit =
                valueOrZero(idea.getAudienceFitScore());

        double transformation =
                valueOrZero(idea.getTransformationScore());

        return
                originality * 0.35
                        + audienceFit * 0.30
                        + transformation * 0.35;
    }

    private double valueOrZero(Double value) {
        return value == null ? 0.0 : value;
    }
}