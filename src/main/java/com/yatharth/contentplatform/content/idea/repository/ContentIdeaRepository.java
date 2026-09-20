package com.yatharth.contentplatform.content.idea.repository;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface ContentIdeaRepository extends JpaRepository<ContentIdea, Long> {

    List<ContentIdea> findByCandidateId(Long candidateId);

    List<ContentIdea> findByCandidateIdOrderByOriginalityScoreDesc(Long candidateId);

    long countByStatus(IdeaStatus status);

    List<ContentIdea> findByStatusOrderByIdDesc(IdeaStatus status);

    List<ContentIdea> findAllByOrderByIdDesc();
}