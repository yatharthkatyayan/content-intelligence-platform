package com.yatharth.contentplatform.content.service;

import com.yatharth.contentplatform.content.entity.CandidateStatus;
import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.repository.ContentCandidateRepository;
import com.yatharth.contentplatform.content.scoring.OpportunityScoringService;
import com.yatharth.contentplatform.exception.DuplicateResourceException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;

@Service
@RequiredArgsConstructor
public class ContentCandidateService {

    private static final double SHORTLIST_THRESHOLD = 70.0;

    private final ContentCandidateRepository candidateRepository;
    private final SourceContentRepository sourceContentRepository;
    private final OpportunityScoringService scoringService;

    @Transactional
    public ContentCandidate analyze(
            Long sourceContentId,
            String niche
    ) {

        SourceContent content =
                sourceContentRepository.findById(sourceContentId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Source content not found: " + sourceContentId
                                )
                        );

        if (candidateRepository
                .existsBySourceContentId(sourceContentId)) {

            throw new DuplicateResourceException(
                    "Candidate already exists for source content " + sourceContentId
            );
        }

        ContentCandidate candidate =
                new ContentCandidate();

        candidate.setSourceContent(content);
        candidate.setStatus(CandidateStatus.ANALYZING);

        applyScore(
                candidate,
                content,
                niche
        );

        return candidateRepository.save(candidate);
    }

    @Transactional
    public ContentCandidate reanalyze(
            Long candidateId,
            String niche
    ) {

        ContentCandidate candidate =
                candidateRepository.findById(candidateId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Candidate not found: " + candidateId
                                )
                        );

        SourceContent content =
                candidate.getSourceContent();

        candidate.setStatus(CandidateStatus.ANALYZING);

        applyScore(
                candidate,
                content,
                niche
        );

        return candidateRepository.save(candidate);
    }

    private void applyScore(
            ContentCandidate candidate,
            SourceContent content,
            String niche
    ) {

        OpportunityScoringService.ScoreResult result =
                scoringService.calculate(
                        content,
                        niche
                );

        candidate.setViralityScore(result.virality());
        candidate.setAudienceFitScore(result.audienceFit());
        candidate.setFreshnessScore(result.freshness());
        candidate.setTopicRelevanceScore(
                result.topicRelevance()
        );
        candidate.setTransformationPotentialScore(
                result.transformationPotential()
        );
        candidate.setNoveltyScore(result.novelty());
        candidate.setRiskPenalty(result.riskPenalty());
        candidate.setOpportunityScore(
                result.opportunityScore()
        );

        candidate.setAnalyzedAt(Instant.now());

        candidate.setStatus(
                result.opportunityScore() >= SHORTLIST_THRESHOLD
                        ? CandidateStatus.SHORTLISTED
                        : CandidateStatus.ANALYZED
        );
    }

    @Transactional(readOnly = true)
    public List<ContentCandidate> getAllCandidates() {
        return candidateRepository.findAll();
    }

    @Transactional(readOnly = true)
    public List<ContentCandidate> getCandidatesByStatus(
            CandidateStatus status) {

        return candidateRepository
                .findByStatusOrderByOpportunityScoreDesc(status);
    }

    @Transactional
    public List<ContentCandidate> analyzeBatch(
            String niche,
            int limit
    ) {
        List<SourceContent> sourceContents =
                sourceContentRepository.findAllByOrderByDiscoveredAtDesc();

        List<ContentCandidate> analyzedCandidates =
                new ArrayList<>();

        for (SourceContent content : sourceContents) {

            if (analyzedCandidates.size() >= limit) {
                break;
            }

            if (candidateRepository.existsBySourceContentId(
                    content.getId())) {
                continue;
            }

            ContentCandidate candidate =
                    analyze(
                            content.getId(),
                            niche
                    );

            analyzedCandidates.add(candidate);
        }

        return analyzedCandidates;
    }
}