package com.yatharth.contentplatform.content.repository;

import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.entity.CandidateStatus;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface ContentCandidateRepository
        extends JpaRepository<ContentCandidate, Long> {

    boolean existsBySourceContentId(Long sourceContentId);

    List<ContentCandidate> findByStatusOrderByOpportunityScoreDesc(
            CandidateStatus status
    );

}