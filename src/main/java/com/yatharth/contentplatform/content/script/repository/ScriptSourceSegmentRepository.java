package com.yatharth.contentplatform.content.script.repository;

import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;

public interface ScriptSourceSegmentRepository
        extends JpaRepository<ScriptSourceSegment, Long> {

    List<ScriptSourceSegment> findByScriptIdOrderBySelectionOrderAsc(
            Long scriptId
    );

    boolean existsByScriptId(Long scriptId);

    @Query("""
            SELECT DISTINCT scriptSourceSegment
            FROM ScriptSourceSegment scriptSourceSegment
            JOIN FETCH scriptSourceSegment.sourceSegment sourceSegment
            JOIN FETCH sourceSegment.sourceContent sourceContent
            WHERE scriptSourceSegment.script.id = :scriptId
            ORDER BY scriptSourceSegment.selectionOrder
            """)
    List<ScriptSourceSegment> findSelectedSegmentsWithSourceContent(
            @Param("scriptId") Long scriptId
    );


}