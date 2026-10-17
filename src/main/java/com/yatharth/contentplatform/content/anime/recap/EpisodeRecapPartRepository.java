package com.yatharth.contentplatform.content.anime.recap;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface EpisodeRecapPartRepository extends JpaRepository<EpisodeRecapPartEntity, Long> {
    List<EpisodeRecapPartEntity> findBySeriesIdOrderByPartNumberAsc(Long seriesId);
}
