package com.yatharth.contentplatform.content.video.media.artifact;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.Optional;

public interface RenderedShortArtifactRepository
        extends JpaRepository<RenderedShortArtifact, Long> {

    Optional<RenderedShortArtifact> findByMediaJobId(Long mediaJobId);

    @Query(
            value = """
                    SELECT *
                    FROM rendered_short_artifacts
                    WHERE status IN ('PENDING', 'RETRY')
                      AND (
                          next_attempt_at IS NULL
                          OR next_attempt_at <= CURRENT_TIMESTAMP
                      )
                    ORDER BY created_at ASC, id ASC
                    LIMIT 1
                    FOR UPDATE SKIP LOCKED
                    """,
            nativeQuery = true
    )
    Optional<RenderedShortArtifact> findNextForSync();
}
