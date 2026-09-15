package com.yatharth.contentplatform.content.script.repository;

import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface ScriptSourceSegmentRepository
        extends JpaRepository<ScriptSourceSegment, Long> {

    List<ScriptSourceSegment> findByScriptIdOrderBySelectionOrderAsc(
            Long scriptId
    );

    boolean existsByScriptId(Long scriptId);

}