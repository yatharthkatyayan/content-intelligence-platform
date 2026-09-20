package com.yatharth.contentplatform.content.pipeline;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface ProductionJobLogRepository
        extends JpaRepository<ProductionJobLog, Long> {

    List<ProductionJobLog> findByProductionJobIdOrderByCreatedAtAsc(
            Long productionJobId
    );
}