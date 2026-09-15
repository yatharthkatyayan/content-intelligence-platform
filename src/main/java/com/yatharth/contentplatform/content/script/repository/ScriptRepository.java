package com.yatharth.contentplatform.content.script.repository;

import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptStatus;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface ScriptRepository extends JpaRepository<Script, Long> {

    List<Script> findByIdeaId(Long ideaId);

    List<Script> findByIdeaIdOrderByCreatedAtDesc(Long ideaId);

    List<Script> findByStatusOrderByCreatedAtDesc(ScriptStatus status);
    Optional<Script> findFirstByIdeaIdOrderByCreatedAtDesc(Long ideaId);
}