package com.yatharth.contentplatform.source.repository;

import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface SourceSegmentRepository
        extends JpaRepository<SourceSegment, Long> {

    List<SourceSegment> findBySourceContentIdOrderBySegmentIndexAsc(
            Long sourceContentId
    );

    boolean existsBySourceContentId(Long sourceContentId);

    long countBySourceContentId(Long sourceContentId);
}