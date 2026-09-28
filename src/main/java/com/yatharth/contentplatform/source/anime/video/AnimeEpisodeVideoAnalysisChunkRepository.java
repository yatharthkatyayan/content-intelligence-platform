package com.yatharth.contentplatform.source.anime.video;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface AnimeEpisodeVideoAnalysisChunkRepository
        extends JpaRepository<AnimeEpisodeVideoAnalysisChunk, Long> {

    Optional<AnimeEpisodeVideoAnalysisChunk>
    findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndStartTimeSecondsAndEndTimeSeconds(
            Long sourceContentId,
            String sourceFingerprint,
            String analysisVersion,
            Double startTimeSeconds,
            Double endTimeSeconds
    );
}
