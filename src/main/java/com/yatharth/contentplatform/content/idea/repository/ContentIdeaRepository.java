package com.yatharth.contentplatform.content.idea.repository;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface ContentIdeaRepository
        extends JpaRepository<ContentIdea, Long> {

    List<ContentIdea> findByCandidateId(Long candidateId);

    List<ContentIdea> findByCandidateIdOrderByOriginalityScoreDesc(
            Long candidateId
    );
}