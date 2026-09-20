package com.yatharth.contentplatform.content.pipeline;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface ContentProductionJobRepository
        extends JpaRepository<ContentProductionJob, Long> {

    Optional<ContentProductionJob> findByIdeaId(Long ideaId);

    boolean existsByIdeaId(Long ideaId);

    List<ContentProductionJob> findAllByOrderByCreatedAtDesc();

    List<ContentProductionJob> findByStatusOrderByCreatedAtDesc(
            ProductionJobStatus status
    );

    long countByStatus(ProductionJobStatus status);

}