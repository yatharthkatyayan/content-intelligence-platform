package com.yatharth.contentplatform.content.admin.anime.service;

import com.yatharth.contentplatform.content.admin.anime.dto.AdminAnimeCandidateResponse;
import com.yatharth.contentplatform.content.admin.anime.dto.AdminAnimeEpisodeDetailResponse;
import com.yatharth.contentplatform.content.admin.anime.dto.AdminAnimeEpisodeSummaryResponse;
import com.yatharth.contentplatform.content.admin.anime.dto.AdminAnimeEpisodeState;
import com.yatharth.contentplatform.content.admin.anime.dto.AdminAnimeOverviewResponse;
import com.yatharth.contentplatform.content.admin.anime.dto.AdminAnimeVideoAnalysisResponse;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobRepository;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobResponse;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobType;
import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationOutboxService;
import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationTestResponse;
import com.yatharth.contentplatform.content.video.media.artifact.RenderedShortAccessResponse;
import com.yatharth.contentplatform.content.video.media.artifact.RenderedShortArtifactService;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.video.AnimeEpisodeVideoAnalysis;
import com.yatharth.contentplatform.source.anime.video.AnimeEpisodeVideoAnalysisRepository;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflow;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowRepository;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowResponse;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowService;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowStage;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowStatus;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceType;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.repository.SourceSegmentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class AdminAnimeService {

    private final SourceContentRepository sourceContentRepository;
    private final SourceSegmentRepository sourceSegmentRepository;
    private final AnimeEpisodeWorkflowRepository workflowRepository;
    private final AnimeEpisodeWorkflowService workflowService;
    private final AnimeEpisodeVideoAnalysisRepository videoAnalysisRepository;
    private final MediaProcessingJobRepository mediaProcessingJobRepository;
    private final MediaJobNotificationOutboxService mediaJobNotificationOutboxService;
    private final RenderedShortArtifactService renderedShortArtifactService;

    @Transactional(readOnly = true)
    public AdminAnimeOverviewResponse getOverview() {
        List<SourceContent> episodes = localAnimeEpisodes();
        List<AnimeEpisodeWorkflow> workflows = workflowRepository.findAll();
        List<MediaProcessingJob> mediaJobs = creativeMediaJobs();

        long episodesWithoutWorkflow = episodes.stream()
                .filter(episode -> workflows.stream().noneMatch(
                        workflow -> workflow.getSourceContent().getId().equals(episode.getId())
                ))
                .count();

        return new AdminAnimeOverviewResponse(
                episodes.size(),
                episodesWithoutWorkflow,
                countWorkflowStatus(workflows, AnimeEpisodeWorkflowStatus.QUEUED),
                countWorkflowStatus(workflows, AnimeEpisodeWorkflowStatus.PROCESSING),
                countWorkflowStatus(workflows, AnimeEpisodeWorkflowStatus.READY),
                countWorkflowStatus(workflows, AnimeEpisodeWorkflowStatus.PAUSED),
                countWorkflowStatus(workflows, AnimeEpisodeWorkflowStatus.FAILED),
                workflows.stream().filter(this::isCompleted).count(),
                countWorkflowStage(workflows, AnimeEpisodeWorkflowStage.MOMENT_HOOK_PLANNING),
                countWorkflowStage(workflows, AnimeEpisodeWorkflowStage.MEDIA_RENDERING),
                mediaJobs.size(),
                countMediaStatus(mediaJobs, MediaProcessingJobStatus.QUEUED),
                countMediaStatus(mediaJobs, MediaProcessingJobStatus.PROCESSING),
                countMediaStatus(mediaJobs, MediaProcessingJobStatus.PAUSED),
                countMediaStatus(mediaJobs, MediaProcessingJobStatus.COMPLETED),
                countMediaStatus(mediaJobs, MediaProcessingJobStatus.FAILED)
        );
    }

    @Transactional(readOnly = true)
    public List<AdminAnimeEpisodeSummaryResponse> getEpisodes(
            AnimeEpisodeWorkflowStatus status,
            AnimeEpisodeWorkflowStage stage,
            AdminAnimeEpisodeState state
    ) {
        List<SourceContent> episodes = localAnimeEpisodes();
        Map<Long, AnimeEpisodeWorkflow> workflowsBySource = workflowRepository.findAll().stream()
                .collect(Collectors.toMap(
                        workflow -> workflow.getSourceContent().getId(),
                        workflow -> workflow
                ));

        Map<Long, List<MediaProcessingJob>> jobsBySource = creativeMediaJobs().stream()
                .filter(job -> job.getSourceContentId() != null)
                .collect(Collectors.groupingBy(MediaProcessingJob::getSourceContentId));

        return episodes.stream()
                .map(episode -> summary(
                        episode,
                        workflowsBySource.get(episode.getId()),
                        jobsBySource.getOrDefault(episode.getId(), List.of())
                ))
                .filter(episode -> status == null || episode.workflowStatus() == status)
                .filter(episode -> stage == null || episode.workflowStage() == stage)
                .filter(episode -> state == null || episode.state() == state)
                .toList();
    }

    @Transactional(readOnly = true)
    public AdminAnimeEpisodeDetailResponse getEpisode(Long sourceContentId) {
        SourceContent episode = requiredLocalAnimeEpisode(sourceContentId);
        AnimeEpisodeWorkflow workflow = workflowRepository
                .findBySourceContentId(sourceContentId)
                .orElse(null);

        List<MediaProcessingJob> jobs = mediaProcessingJobRepository
                .findBySourceContentIdAndJobTypeOrderByCandidateIndexAsc(
                        sourceContentId,
                        MediaProcessingJobType.CREATIVE_RENDER
                );

        AdminAnimeVideoAnalysisResponse videoAnalysis = videoAnalysisRepository
                .findTopBySourceContentIdOrderByCreatedAtDesc(sourceContentId)
                .map(this::videoAnalysisResponse)
                .orElse(null);

        List<AdminAnimeCandidateResponse> candidates = workflow == null
                ? List.of()
                : candidateResponses(sourceContentId, workflow, jobs);

        return new AdminAnimeEpisodeDetailResponse(
                summary(episode, workflow, jobs),
                workflow == null ? null : AnimeEpisodeWorkflowResponse.from(workflow),
                videoAnalysis,
                candidates,
                jobs.stream().map(MediaProcessingJobResponse::from).toList()
        );
    }

    @Transactional(readOnly = true)
    public List<MediaProcessingJobResponse> getCreativeMediaJobs(
            MediaProcessingJobStatus status,
            Long sourceContentId
    ) {
        return creativeMediaJobs().stream()
                .filter(job -> sourceContentId == null
                        || sourceContentId.equals(job.getSourceContentId()))
                .filter(job -> status == null || job.getStatus() == status)
                .map(MediaProcessingJobResponse::from)
                .toList();
    }

    @Transactional
    public RenderedShortAccessResponse ensureGeneratedVideoAccess(
            String outputFileName,
            Integer durationSeconds
    ) {
        return renderedShortArtifactService.ensureGeneratedVideoAccess(
                outputFileName,
                durationSeconds
        );
    }

    @Transactional
    public RenderedShortAccessResponse ensureRenderedShortAccess(
            Long mediaJobId
    ) {
        return renderedShortArtifactService.ensureAccess(mediaJobId);
    }

    @Transactional(readOnly = true)
    public RenderedShortAccessResponse getRenderedShortAccess(
            Long mediaJobId
    ) {
        return renderedShortArtifactService.getAccess(mediaJobId);
    }

    @Transactional
    public MediaJobNotificationTestResponse enqueueMediaJobNotificationTest(
            Long mediaJobId
    ) {
        MediaProcessingJob job = mediaProcessingJobRepository.findById(mediaJobId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Media processing job not found: " + mediaJobId
                ));

        return MediaJobNotificationTestResponse.from(
                mediaJobNotificationOutboxService.recordTestNotification(job)
        );
    }

    @Transactional(readOnly = true)
    public MediaProcessingJobResponse getCreativeMediaJob(Long mediaJobId) {
        MediaProcessingJob job = mediaProcessingJobRepository.findById(mediaJobId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Media processing job not found: " + mediaJobId
                ));

        if (job.getJobType() != MediaProcessingJobType.CREATIVE_RENDER) {
            throw new ResourceNotFoundException(
                    "Creative media processing job not found: " + mediaJobId
            );
        }

        return MediaProcessingJobResponse.from(job);
    }

    private List<SourceContent> localAnimeEpisodes() {
        return sourceContentRepository
                .findBySourceTypeOrderByDiscoveredAtDesc(SourceType.LOCAL_ANIME);
    }

    private SourceContent requiredLocalAnimeEpisode(Long sourceContentId) {
        SourceContent episode = sourceContentRepository.findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found: " + sourceContentId
                ));

        if (episode.getSource() == null
                || episode.getSource().getType() != SourceType.LOCAL_ANIME) {
            throw new ResourceNotFoundException(
                    "Local anime source content not found: " + sourceContentId
            );
        }

        return episode;
    }

    private List<MediaProcessingJob> creativeMediaJobs() {
        return mediaProcessingJobRepository
                .findByJobTypeOrderByCreatedAtDesc(MediaProcessingJobType.CREATIVE_RENDER);
    }

    private AdminAnimeEpisodeSummaryResponse summary(
            SourceContent episode,
            AnimeEpisodeWorkflow workflow,
            List<MediaProcessingJob> mediaJobs
    ) {
        long sourceSegmentCount = sourceSegmentRepository.countBySourceContentId(episode.getId());

        return new AdminAnimeEpisodeSummaryResponse(
                episode.getId(),
                episode.getAuthorName(),
                episode.getTitle(),
                episode.getUrl(),
                episode.getDurationSeconds(),
                episode.getDiscoveredAt(),
                deriveEpisodeState(workflow, mediaJobs),
                sourceSegmentCount,
                workflow == null ? null : workflow.getId(),
                workflow == null ? null : workflow.getStatus(),
                workflow == null ? null : workflow.getStage(),
                workflow == null ? null : workflow.getRetryCount(),
                workflow == null ? null : workflow.getNextAttemptAt(),
                workflow == null ? null : workflow.getErrorMessage(),
                workflow != null && workflow.getAudioCompletedAt() != null,
                workflow != null && workflow.getVideoCompletedAt() != null,
                workflow != null && workflow.getIntelligenceCompletedAt() != null,
                workflow != null
                        && workflow.getAnalysisProxyCompletedAt() != null
                        && workflow.getAudioCompletedAt() != null
                        && workflow.getVideoCompletedAt() != null
                        && workflow.getTranscriptVerifiedAt() != null
                        && workflow.getIntelligenceCompletedAt() != null,
                workflow == null ? null : workflow.getDiscoveredCandidateCount(),
                mediaJobs.size(),
                countMediaStatus(mediaJobs, MediaProcessingJobStatus.QUEUED),
                countMediaStatus(mediaJobs, MediaProcessingJobStatus.PROCESSING),
                countMediaStatus(mediaJobs, MediaProcessingJobStatus.PAUSED),
                countMediaStatus(mediaJobs, MediaProcessingJobStatus.COMPLETED),
                countMediaStatus(mediaJobs, MediaProcessingJobStatus.FAILED),
                workflow == null ? episode.getDiscoveredAt() : workflow.getUpdatedAt()
        );
    }

    private List<AdminAnimeCandidateResponse> candidateResponses(
            Long sourceContentId,
            AnimeEpisodeWorkflow workflow,
            List<MediaProcessingJob> jobs
    ) {
        List<CandidateMoment> candidates = new ArrayList<>(
                workflowService.loadDiscoveredCandidates(workflow)
        );

        candidates.sort(
                Comparator
                        .comparing(
                                CandidateMoment::interestScore,
                                Comparator.nullsLast(Comparator.reverseOrder())
                        )
                        .thenComparing(candidate -> candidateKey(sourceContentId, candidate))
        );

        Map<String, MediaProcessingJob> jobsByCandidateKey = new HashMap<>();
        for (MediaProcessingJob job : jobs) {
            if (job.getCandidateKey() != null) {
                jobsByCandidateKey.merge(
                        job.getCandidateKey(),
                        job,
                        this::newerMediaJob
                );
            }
        }

        List<AdminAnimeCandidateResponse> responses = new ArrayList<>();
        for (int index = 0; index < candidates.size(); index++) {
            CandidateMoment candidate = candidates.get(index);
            String candidateKey = candidateKey(sourceContentId, candidate);
            MediaProcessingJob job = jobsByCandidateKey.get(candidateKey);

            responses.add(
                    new AdminAnimeCandidateResponse(
                            index,
                            candidateKey,
                            candidate.interestScore(),
                            candidate.reason(),
                            candidate.storyAngle(),
                            candidate.segmentIds(),
                            job == null ? null : job.getId(),
                            job == null ? null : job.getStatus(),
                            job == null ? null : job.getRetryCount(),
                            job == null ? null : job.getOutputFilePath(),
                            job == null ? null : job.getDurationSeconds(),
                            job == null ? null : job.getErrorMessage()
                    )
            );
        }

        return List.copyOf(responses);
    }


    private MediaProcessingJob newerMediaJob(
            MediaProcessingJob first,
            MediaProcessingJob second
    ) {
        if (first.getCreatedAt() == null && second.getCreatedAt() != null) {
            return second;
        }
        if (second.getCreatedAt() == null && first.getCreatedAt() != null) {
            return first;
        }
        if (first.getCreatedAt() != null && second.getCreatedAt() != null) {
            int comparison = second.getCreatedAt().compareTo(first.getCreatedAt());
            if (comparison > 0) {
                return second;
            }
            if (comparison < 0) {
                return first;
            }
        }

        if (first.getId() == null) {
            return second;
        }
        if (second.getId() == null) {
            return first;
        }
        return second.getId() > first.getId() ? second : first;
    }

    private AdminAnimeEpisodeState deriveEpisodeState(
            AnimeEpisodeWorkflow workflow,
            List<MediaProcessingJob> mediaJobs
    ) {
        if (workflow == null) {
            return AdminAnimeEpisodeState.INGESTED;
        }

        if (workflow.getStatus() == AnimeEpisodeWorkflowStatus.PAUSED) {
            return AdminAnimeEpisodeState.PAUSED;
        }
        if (workflow.getStatus() == AnimeEpisodeWorkflowStatus.FAILED) {
            return AdminAnimeEpisodeState.FAILED;
        }
        if (workflow.getStatus() == AnimeEpisodeWorkflowStatus.COMPLETED) {
            return AdminAnimeEpisodeState.COMPLETED;
        }
        if (workflow.getStatus() == AnimeEpisodeWorkflowStatus.COMPLETED_WITH_FAILURES) {
            return AdminAnimeEpisodeState.COMPLETED_WITH_FAILURES;
        }

        if (workflow.getStage() == AnimeEpisodeWorkflowStage.ANALYSIS_PROXY
                || workflow.getStage() == AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING
                || workflow.getStage() == AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING
                || workflow.getStage() == AnimeEpisodeWorkflowStage.CAPTION_VALIDATION
                || workflow.getStage() == AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE) {
            return workflow.getStatus() == AnimeEpisodeWorkflowStatus.PROCESSING
                    ? AdminAnimeEpisodeState.PREPROCESSING
                    : AdminAnimeEpisodeState.PREPROCESSING_QUEUED;
        }

        if (workflow.getStage() == AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED
                || workflow.getStatus() == AnimeEpisodeWorkflowStatus.READY) {
            return AdminAnimeEpisodeState.READY;
        }

        if (workflow.getStage() == AnimeEpisodeWorkflowStage.MOMENT_HOOK_PLANNING) {
            return workflow.getStatus() == AnimeEpisodeWorkflowStatus.PROCESSING
                    ? AdminAnimeEpisodeState.CREATIVE_PLANNING
                    : AdminAnimeEpisodeState.CREATIVE_QUEUED;
        }

        if (workflow.getStage() == AnimeEpisodeWorkflowStage.MEDIA_RENDERING) {
            boolean hasProcessingMedia = mediaJobs.stream()
                    .anyMatch(job -> job.getStatus() == MediaProcessingJobStatus.PROCESSING);
            return hasProcessingMedia
                    ? AdminAnimeEpisodeState.RENDERING
                    : AdminAnimeEpisodeState.MEDIA_QUEUED;
        }

        return AdminAnimeEpisodeState.CREATIVE_QUEUED;
    }

    private AdminAnimeVideoAnalysisResponse videoAnalysisResponse(
            AnimeEpisodeVideoAnalysis analysis
    ) {
        return new AdminAnimeVideoAnalysisResponse(
                analysis.getId(),
                analysis.getAnalysisVersion(),
                analysis.getEpisodeDurationSeconds(),
                analysis.getChunkSeconds(),
                analysis.getEditCount(),
                analysis.getCreatedAt(),
                analysis.getUpdatedAt()
        );
    }

    private long countWorkflowStatus(
            List<AnimeEpisodeWorkflow> workflows,
            AnimeEpisodeWorkflowStatus status
    ) {
        return workflows.stream()
                .filter(workflow -> workflow.getStatus() == status)
                .count();
    }

    private long countWorkflowStage(
            List<AnimeEpisodeWorkflow> workflows,
            AnimeEpisodeWorkflowStage stage
    ) {
        return workflows.stream()
                .filter(workflow -> workflow.getStage() == stage)
                .count();
    }

    private boolean isCompleted(AnimeEpisodeWorkflow workflow) {
        return workflow.getStatus() == AnimeEpisodeWorkflowStatus.COMPLETED
                || workflow.getStatus() == AnimeEpisodeWorkflowStatus.COMPLETED_WITH_FAILURES;
    }

    private long countMediaStatus(
            List<MediaProcessingJob> jobs,
            MediaProcessingJobStatus status
    ) {
        return jobs.stream()
                .filter(job -> job.getStatus() == status)
                .count();
    }

    private String candidateKey(
            Long sourceContentId,
            CandidateMoment candidate
    ) {
        if (candidate == null
                || candidate.segmentIds() == null
                || candidate.segmentIds().isEmpty()) {
            throw new IllegalStateException(
                    "Persisted anime candidate has no source segment IDs"
            );
        }

        String segmentIdentity = candidate.segmentIds().stream()
                .sorted()
                .map(String::valueOf)
                .collect(Collectors.joining(","));

        String material = sourceContentId + "|MOMENT_HOOK|" + segmentIdentity;

        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            return HexFormat.of().formatHex(
                    digest.digest(material.getBytes(StandardCharsets.UTF_8))
            );
        } catch (NoSuchAlgorithmException exception) {
            throw new IllegalStateException("SHA-256 is unavailable", exception);
        }
    }
}

