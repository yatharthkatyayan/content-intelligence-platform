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

    Optional<MediaProcessingJob> findFirstBySourceContentIdAndCandidateKeyAndJobTypeOrderByCreatedAtDesc(
            Long sourceContentId,
            String candidateKey,
            MediaProcessingJobType jobType
    );

    Optional<MediaProcessingJob> findBySourceContentIdAndCandidateKeyAndRenderRevisionAndJobType(
            Long sourceContentId,
            String candidateKey,
            String renderRevision,
            MediaProcessingJobType jobType
    );

    Optional<MediaProcessingJob> findFirstByOutputFilePathAndJobTypeOrderByCreatedAtDesc(
            String outputFilePath,
            MediaProcessingJobType jobType
    );

    List<MediaProcessingJob> findBySourceContentIdAndJobTypeOrderByCandidateIndexAsc(
            Long sourceContentId,
            MediaProcessingJobType jobType
    );

    List<MediaProcessingJob> findByStatusOrderByCreatedAtAsc(
            MediaProcessingJobStatus status
    );

    List<MediaProcessingJob> findByJobTypeOrderByCreatedAtDesc(
            MediaProcessingJobType jobType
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
          AND job.productionJob IS NOT NULL
        """)
    Optional<Long> findProductionJobIdById(
            @Param("jobId") Long jobId
    );
}
