package com.yatharth.contentplatform.publication.repository;

import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface PublicationRepository extends JpaRepository<Publication, Long> {

    Optional<Publication> findByVideoId(Long videoId);

    Optional<Publication> findByMediaJobId(Long mediaJobId);

    List<Publication> findByStatusOrderByCreatedAtAsc(PublicationStatus status);

    boolean existsByVideoId(Long videoId);

    boolean existsByMediaJobId(Long mediaJobId);

    long countByStatus(PublicationStatus status);

    List<Publication> findAllByOrderByIdDesc();

    List<Publication> findByStatusOrderByIdDesc(PublicationStatus status);
}
