package com.yatharth.contentplatform.source.repository;

import com.yatharth.contentplatform.source.entity.Source;
import com.yatharth.contentplatform.source.entity.SourceType;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface SourceRepository extends JpaRepository<Source, Long> {

    Optional<Source> findByTypeAndEnabledTrue(SourceType type);
}