package com.yatharth.contentplatform.source.anime.workflow;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.List;
import java.util.Optional;

public interface AnimeEpisodeWorkflowRepository
        extends JpaRepository<AnimeEpisodeWorkflow, Long> {

    Optional<AnimeEpisodeWorkflow> findBySourceContentId(Long sourceContentId);

    List<AnimeEpisodeWorkflow> findAllByStatus(
            AnimeEpisodeWorkflowStatus status
    );

    @Query(
            value = """
                    SELECT *
                    FROM anime_episode_workflows
                    WHERE status = 'QUEUED'
                      AND (
                          next_attempt_at IS NULL
                          OR next_attempt_at <= CURRENT_TIMESTAMP
                      )
                    ORDER BY
                        COALESCE(next_attempt_at, created_at) ASC,
                        created_at ASC
                    LIMIT 1
                    FOR UPDATE SKIP LOCKED
                    """,
            nativeQuery = true
    )
    Optional<AnimeEpisodeWorkflow> findNextQueuedForUpdate();
}
