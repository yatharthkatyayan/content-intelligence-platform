package com.yatharth.contentplatform.content.anime.recap;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface EpisodeRecapSeriesRepository extends JpaRepository<EpisodeRecapSeriesEntity, Long> {
    Optional<EpisodeRecapSeriesEntity> findBySourceContentIdAndSourceFingerprintAndSeriesRevision(
            Long sourceContentId, String sourceFingerprint, String seriesRevision);
}
