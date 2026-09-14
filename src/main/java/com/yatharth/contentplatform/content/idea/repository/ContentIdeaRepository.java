package com.yatharth.contentplatform.content.idea.repository;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface ContentIdeaRepository
        extends JpaRepository<ContentIdea, Long> {

    boolean existsByCandidateId(Long candidateId);

    Optional<ContentIdea> findByCandidateId(Long candidateId);
}