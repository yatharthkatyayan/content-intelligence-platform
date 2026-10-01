package com.yatharth.contentplatform.source.anime.intelligence;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface AnimeEpisodeIntelligenceRepository
        extends JpaRepository<AnimeEpisodeIntelligence, Long> {

    Optional<AnimeEpisodeIntelligence>
    findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndModel(
            Long sourceContentId,
            String sourceFingerprint,
            String analysisVersion,
            String model
    );

    Optional<AnimeEpisodeIntelligence> findTopBySourceContentIdOrderByCreatedAtDesc(
            Long sourceContentId
    );

    Optional<AnimeEpisodeIntelligence> findTopBySourceContentIdAndSourceFingerprintOrderByCreatedAtDesc(
            Long sourceContentId,
            String sourceFingerprint
    );
}
