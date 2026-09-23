package com.yatharth.contentplatform.source.repository;

import com.yatharth.contentplatform.source.entity.SourceContent;
import jakarta.persistence.LockModeType;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;

public interface SourceContentRepository
        extends JpaRepository<SourceContent, Long> {

    boolean existsBySourceIdAndExternalId(
            Long sourceId,
            String externalId
    );

    Optional<SourceContent> findBySourceIdAndExternalId(
            Long sourceId,
            String externalId
    );

    Optional<SourceContent> findById(Long id);

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("""
            SELECT sourceContent
            FROM SourceContent sourceContent
            WHERE sourceContent.id = :id
            """)
    Optional<SourceContent> findByIdForUpdate(
            @Param("id") Long id
    );

    List<SourceContent> findAllByOrderByDiscoveredAtDesc();

    List<SourceContent> findBySourceId(Long sourceId);
}
