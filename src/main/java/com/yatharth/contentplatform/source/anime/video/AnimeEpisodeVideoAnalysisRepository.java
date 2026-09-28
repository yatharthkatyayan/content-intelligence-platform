package com.yatharth.contentplatform.source.anime.video;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface AnimeEpisodeVideoAnalysisRepository
        extends JpaRepository<AnimeEpisodeVideoAnalysis, Long> {

    Optional<AnimeEpisodeVideoAnalysis> findTopBySourceContentIdOrderByCreatedAtDesc(
            Long sourceContentId
    );

    Optional<AnimeEpisodeVideoAnalysis>
    findBySourceContentIdAndSourceFingerprintAndAnalysisVersion(
            Long sourceContentId,
            String sourceFingerprint,
            String analysisVersion
    );
}
