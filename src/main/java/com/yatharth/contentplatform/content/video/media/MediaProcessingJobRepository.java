package com.yatharth.contentplatform.content.video.media;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;

public interface MediaProcessingJobRepository
        extends JpaRepository<MediaProcessingJob, Long> {

    Optional<MediaProcessingJob> findByProductionJobId(
            Long productionJobId
    );

    List<MediaProcessingJob> findByStatusOrderByCreatedAtAsc(
            MediaProcessingJobStatus status
    );

    long countByStatus(MediaProcessingJobStatus status);

    @Query(
            value = """
                    SELECT *
                    FROM media_processing_jobs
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
    Optional<MediaProcessingJob> findNextQueuedForUpdate();

    @Query("""
        SELECT job.productionJob.id
        FROM MediaProcessingJob job
        WHERE job.id = :jobId
        """)
    Optional<Long> findProductionJobIdById(
            @Param("jobId") Long jobId
    );
}