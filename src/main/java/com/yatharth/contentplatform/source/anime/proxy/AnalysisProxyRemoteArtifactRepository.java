package com.yatharth.contentplatform.source.anime.proxy;

import org.springframework.data.jpa.repository.JpaRepository;
import java.time.Instant;
import java.util.Optional;

public interface AnalysisProxyRemoteArtifactRepository extends JpaRepository<AnalysisProxyRemoteArtifact, Long> {
    Optional<AnalysisProxyRemoteArtifact> findBySourceContentId(Long sourceContentId);
    Optional<AnalysisProxyRemoteArtifact> findFirstByStatusAndExpiresAtLessThanEqualOrderByExpiresAtAsc(
            AnalysisProxyRemoteArtifactStatus status, Instant expiresAt);
}
