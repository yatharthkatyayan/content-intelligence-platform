package com.yatharth.contentplatform.content.pipeline;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface ContentProductionJobRepository
        extends JpaRepository<ContentProductionJob, Long> {

    Optional<ContentProductionJob> findByIdeaId(Long ideaId);

    boolean existsByIdeaId(Long ideaId);
}