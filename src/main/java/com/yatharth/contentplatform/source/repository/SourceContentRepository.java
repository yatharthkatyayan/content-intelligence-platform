package com.yatharth.contentplatform.source.repository;

import com.yatharth.contentplatform.source.entity.SourceContent;
import org.springframework.data.jpa.repository.JpaRepository;

public interface SourceContentRepository
        extends JpaRepository<SourceContent, Long> {

    boolean existsBySourceIdAndExternalId(
            Long sourceId,
            String externalId
    );
}