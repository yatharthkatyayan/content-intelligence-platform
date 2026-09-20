package com.yatharth.contentplatform.content.video.repository;

import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface VideoRepository extends JpaRepository<Video, Long> {

    Optional<Video> findByIdeaId(Long ideaId);

    boolean existsByIdeaId(Long ideaId);

    List<Video> findByStatusOrderByCreatedAtDesc(VideoStatus status);

    List<Video> findAllByOrderByIdDesc();

    List<Video> findByStatusOrderByIdDesc(VideoStatus status);

    long countByStatus(VideoStatus status);
}