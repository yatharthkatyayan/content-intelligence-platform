package com.yatharth.contentplatform.source.repository;

import com.yatharth.contentplatform.source.entity.SourceContent;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface SourceContentRepository
        extends JpaRepository<SourceContent, Long> {

    boolean existsBySourceIdAndExternalId(
            Long sourceId,
            String externalId
    );

    Optional<SourceContent> findById(Long id);

    List<SourceContent> findAllByOrderByDiscoveredAtDesc();
    List<SourceContent> findBySourceId(Long sourceId);
}