package com.yatharth.contentplatform.content.admin.service;

import com.yatharth.contentplatform.content.admin.dto.AdminIdeaResponse;
import com.yatharth.contentplatform.content.admin.dto.AdminPublicationResponse;
import com.yatharth.contentplatform.content.admin.dto.AdminVideoResponse;
import com.yatharth.contentplatform.content.admin.dto.DashboardOverviewResponse;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJob;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJobRepository;
import com.yatharth.contentplatform.content.pipeline.ProductionJobStatus;
import com.yatharth.contentplatform.content.pipeline.dto.ProductionJobResponse;
import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobRepository;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.repository.PublicationRepository;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;
import com.yatharth.contentplatform.content.video.repository.VideoRepository;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
public class AdminDashboardService {

    private final ContentProductionJobRepository productionJobRepository;
    private final ContentIdeaRepository contentIdeaRepository;
    private final VideoRepository videoRepository;
    private final PublicationRepository publicationRepository;
    private final MediaProcessingJobRepository mediaProcessingJobRepository;

    @Transactional(readOnly = true)
    public List<ProductionJobResponse> getProductionJobs(
            ProductionJobStatus status
    ) {

        List<ContentProductionJob> jobs =
                status == null
                        ? productionJobRepository.findAllByOrderByCreatedAtDesc()
                        : productionJobRepository.findByStatusOrderByCreatedAtDesc(status);

        return jobs.stream()
                .map(job -> {

                    MediaProcessingJob mediaJob =
                            mediaProcessingJobRepository
                                    .findByProductionJobId(job.getId())
                                    .orElse(null);

                    return ProductionJobResponse.from(
                            job,
                            mediaJob
                    );
                })
                .toList();
    }

    @Transactional(readOnly = true)
    public ProductionJobResponse getProductionJob(Long jobId) {

        ContentProductionJob job =
                productionJobRepository.findById(jobId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Production job not found: " + jobId
                                )
                        );

        MediaProcessingJob mediaJob =
                mediaProcessingJobRepository
                        .findByProductionJobId(job.getId())
                        .orElse(null);

        return ProductionJobResponse.from(
                job,
                mediaJob
        );
    }

    @Transactional(readOnly = true)
    public DashboardOverviewResponse getDashboardOverview() {

        long totalIdeas = contentIdeaRepository.count();

        long selectedIdeas =
                contentIdeaRepository.countByStatus(IdeaStatus.SELECTED);

        long pendingIdeas =
                contentIdeaRepository.countByStatus(IdeaStatus.GENERATED);

        long processingJobs =
                productionJobRepository.countByStatus(
                        ProductionJobStatus.PROCESSING
                );

        long completedJobs =
                productionJobRepository.countByStatus(
                        ProductionJobStatus.COMPLETED
                );

        long failedJobs =
                productionJobRepository.countByStatus(
                        ProductionJobStatus.FAILED
                );

        long rejectedJobs =
                productionJobRepository.countByStatus(
                        ProductionJobStatus.REJECTED
                );

        long totalVideos = videoRepository.count();

        long publishReadyVideos =
                videoRepository.countByStatus(VideoStatus.PUBLISH_READY);

        long pendingApproval =
                publicationRepository.countByStatus(
                        PublicationStatus.PENDING_UPLOAD
                )
                        + publicationRepository.countByStatus(
                        PublicationStatus.UPLOADING
                )
                        + publicationRepository.countByStatus(
                        PublicationStatus.YOUTUBE_PROCESSING
                )
                        + publicationRepository.countByStatus(
                        PublicationStatus.YOUTUBE_UNLISTED
                )
                        + publicationRepository.countByStatus(
                        PublicationStatus.READY_FOR_PUBLISHING
                );

        long approved =
                publicationRepository.countByStatus(
                        PublicationStatus.APPROVED
                )
                        + publicationRepository.countByStatus(
                        PublicationStatus.FINALIZING
                )
                        + publicationRepository.countByStatus(
                        PublicationStatus.SCHEDULED
                );

        long published =
                publicationRepository.countByStatus(
                        PublicationStatus.PUBLISHED
                );

        return new DashboardOverviewResponse(
                new DashboardOverviewResponse.IdeaCounts(
                        totalIdeas,
                        selectedIdeas,
                        pendingIdeas
                ),
                new DashboardOverviewResponse.ProductionCounts(
                        processingJobs,
                        completedJobs,
                        failedJobs,
                        rejectedJobs
                ),
                new DashboardOverviewResponse.VideoCounts(
                        totalVideos,
                        publishReadyVideos
                ),
                new DashboardOverviewResponse.PublicationCounts(
                        pendingApproval,
                        approved,
                        published
                )
        );
    }

    @Transactional(readOnly = true)
    public List<AdminIdeaResponse> getIdeas(IdeaStatus status) {

        List<ContentIdea> ideas =
                status == null
                        ? contentIdeaRepository.findAllByOrderByIdDesc()
                        : contentIdeaRepository.findByStatusOrderByIdDesc(status);

        return ideas.stream()
                .map(AdminIdeaResponse::from)
                .toList();
    }

    @Transactional(readOnly = true)
    public List<AdminVideoResponse> getVideos(VideoStatus status) {

        List<Video> videos =
                status == null
                        ? videoRepository.findAllByOrderByIdDesc()
                        : videoRepository.findByStatusOrderByIdDesc(status);

        return videos.stream()
                .map(AdminVideoResponse::from)
                .toList();
    }


    @Transactional(readOnly = true)
    public List<AdminPublicationResponse> getPublications(
            PublicationStatus status
    ) {

        List<Publication> publications =
                status == null
                        ? publicationRepository.findAllByOrderByIdDesc()
                        : publicationRepository.findByStatusOrderByIdDesc(status);

        return publications.stream()
                .map(AdminPublicationResponse::from)
                .toList();
    }


}