package com.yatharth.contentplatform.content.repository;

import com.yatharth.contentplatform.content.entity.CandidateStatus;
import com.yatharth.contentplatform.content.entity.ContentCandidate;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface ContentCandidateRepository
        extends JpaRepository<ContentCandidate, Long> {

    boolean existsBySourceContentId(Long sourceContentId);

    Optional<ContentCandidate> findBySourceContentId(Long sourceContentId);

    List<ContentCandidate> findByStatusOrderByOpportunityScoreDesc(
            CandidateStatus status
    );
}