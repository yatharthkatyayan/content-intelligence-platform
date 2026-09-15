package com.yatharth.contentplatform.content.lineage.service;

import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.content.lineage.dto.DiscoveredContentResponse;
import com.yatharth.contentplatform.content.lineage.dto.VideoLineageResponse;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJob;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJobRepository;
import com.yatharth.contentplatform.content.repository.ContentCandidateRepository;
import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import com.yatharth.contentplatform.content.script.repository.ScriptRepository;
import com.yatharth.contentplatform.content.script.repository.ScriptSourceSegmentRepository;
import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.repository.VideoRepository;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.repository.SourceSegmentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class ContentLineageService {

    private final VideoRepository videoRepository;
    private final ContentIdeaRepository ideaRepository;
    private final ScriptRepository scriptRepository;
    private final ScriptSourceSegmentRepository scriptSourceSegmentRepository;
    private final ContentProductionJobRepository productionJobRepository;
    private final ContentCandidateRepository candidateRepository;
    private final SourceContentRepository sourceContentRepository;
    private final SourceSegmentRepository sourceSegmentRepository;

    public VideoLineageResponse getVideoLineage(Long videoId) {

        Video video = videoRepository.findById(videoId)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Video not found: " + videoId
                        )
                );

        ContentIdea selectedIdea = video.getIdea();

        ContentCandidate candidate = selectedIdea.getCandidate();

        SourceContent sourceContent = candidate.getSourceContent();

        List<ContentIdea> ideas =
                ideaRepository.findByCandidateId(candidate.getId());

        Script script =
                scriptRepository
                        .findFirstByIdeaIdOrderByCreatedAtDesc(
                                selectedIdea.getId()
                        )
                        .orElse(null);

        List<ScriptSourceSegment> selectedSegments =
                script == null
                        ? List.of()
                        : scriptSourceSegmentRepository
                        .findByScriptIdOrderBySelectionOrderAsc(
                                script.getId()
                        );

        List<SourceSegment> sourceSegments =
                sourceSegmentRepository
                        .findBySourceContentIdOrderBySegmentIndexAsc(
                                sourceContent.getId()
                        );

        ContentProductionJob productionJob =
                productionJobRepository
                        .findByIdeaId(selectedIdea.getId())
                        .orElse(null);

        return new VideoLineageResponse(
                toVideoData(video),
                toSourceData(sourceContent),
                toCandidateData(candidate),
                ideas.stream()
                        .map(this::toIdeaData)
                        .toList(),
                toIdeaData(selectedIdea),
                toScriptData(script),
                sourceSegments.stream()
                        .map(this::toSourceSegmentData)
                        .toList(),
                selectedSegments.stream()
                        .map(this::toSelectedSegmentData)
                        .toList(),
                toProductionData(productionJob)
        );
    }

    public List<DiscoveredContentResponse> getAllDiscoveredContent() {

        return sourceContentRepository
                .findAllByOrderByDiscoveredAtDesc()
                .stream()
                .map(sourceContent -> {

                    ContentCandidate candidate =
                            candidateRepository
                                    .findBySourceContentId(
                                            sourceContent.getId()
                                    )
                                    .orElse(null);

                    return new DiscoveredContentResponse(
                            toDiscoveredSourceData(sourceContent),
                            toDiscoveredCandidateData(candidate)
                    );
                })
                .toList();
    }

    private VideoLineageResponse.VideoData toVideoData(
            Video video
    ) {
        return new VideoLineageResponse.VideoData(
                video.getId(),
                video.getTitle(),
                video.getFilePath(),
                video.getDurationSeconds(),
                video.getStatus().name(),
                video.getQualityScore(),
                video.getRiskScore(),
                video.getCreatedAt(),
                video.getUpdatedAt()
        );
    }

    private VideoLineageResponse.SourceData toSourceData(
            SourceContent source
    ) {
        return new VideoLineageResponse.SourceData(
                source.getId(),
                source.getExternalId(),
                source.getTitle(),
                source.getDescription(),
                source.getUrl(),
                source.getThumbnailUrl(),
                source.getAuthorName(),
                source.getPublishedAt(),
                source.getDurationSeconds(),
                source.getViewCount(),
                source.getLikeCount(),
                source.getCommentCount(),
                source.getDiscoveredAt()
        );
    }

    private VideoLineageResponse.CandidateData toCandidateData(
            ContentCandidate candidate
    ) {
        return new VideoLineageResponse.CandidateData(
                candidate.getId(),
                candidate.getStatus().name(),
                candidate.getViralityScore(),
                candidate.getAudienceFitScore(),
                candidate.getFreshnessScore(),
                candidate.getTopicRelevanceScore(),
                candidate.getTransformationPotentialScore(),
                candidate.getNoveltyScore(),
                candidate.getRiskPenalty(),
                candidate.getOpportunityScore(),
                candidate.getAnalyzedAt(),
                candidate.getCreatedAt()
        );
    }

    private VideoLineageResponse.IdeaData toIdeaData(
            ContentIdea idea
    ) {
        return new VideoLineageResponse.IdeaData(
                idea.getId(),
                idea.getTitle(),
                idea.getHook(),
                idea.getAngle(),
                idea.getDescription(),
                idea.getStatus().name(),
                idea.getOriginalityScore(),
                idea.getAudienceFitScore(),
                idea.getTransformationScore(),
                idea.getCreatedAt(),
                idea.getUpdatedAt()
        );
    }

    private VideoLineageResponse.ScriptData toScriptData(
            Script script
    ) {
        if (script == null) {
            return null;
        }

        return new VideoLineageResponse.ScriptData(
                script.getId(),
                script.getTitle(),
                script.getHook(),
                script.getBody(),
                script.getCallToAction(),
                script.getEstimatedDurationSeconds(),
                script.getStatus().name(),
                script.getCreatedAt(),
                script.getUpdatedAt()
        );
    }

    private VideoLineageResponse.SourceSegmentData toSourceSegmentData(
            SourceSegment segment
    ) {
        return new VideoLineageResponse.SourceSegmentData(
                segment.getId(),
                segment.getSegmentIndex(),
                segment.getStartTimeSeconds(),
                segment.getEndTimeSeconds(),
                segment.getText(),
                segment.getCreatedAt()
        );
    }

    private VideoLineageResponse.SelectedSegmentData
    toSelectedSegmentData(
            ScriptSourceSegment segment
    ) {
        return new VideoLineageResponse.SelectedSegmentData(
                segment.getId(),
                segment.getSourceSegment().getId(),
                segment.getSelectionOrder(),
                segment.getRelevanceScore(),
                segment.getCreatedAt()
        );
    }

    private VideoLineageResponse.ProductionData toProductionData(
            ContentProductionJob job
    ) {
        if (job == null) {
            return null;
        }

        return new VideoLineageResponse.ProductionData(
                job.getId(),
                job.getStatus().name(),
                job.getCurrentStage() == null
                        ? null
                        : job.getCurrentStage().name(),
                job.getErrorMessage(),
                job.getRetryCount(),
                job.getStartedAt(),
                job.getCompletedAt(),
                job.getCreatedAt(),
                job.getUpdatedAt()
        );
    }

    private DiscoveredContentResponse.SourceData
    toDiscoveredSourceData(
            SourceContent source
    ) {
        return new DiscoveredContentResponse.SourceData(
                source.getId(),
                source.getSource().getId(),
                source.getExternalId(),
                source.getTitle(),
                source.getDescription(),
                source.getUrl(),
                source.getThumbnailUrl(),
                source.getAuthorName(),
                source.getPublishedAt(),
                source.getDurationSeconds(),
                source.getViewCount(),
                source.getLikeCount(),
                source.getCommentCount(),
                source.getDiscoveredAt()
        );
    }

    private DiscoveredContentResponse.CandidateData
    toDiscoveredCandidateData(
            ContentCandidate candidate
    ) {
        if (candidate == null) {
            return null;
        }

        return new DiscoveredContentResponse.CandidateData(
                candidate.getId(),
                candidate.getStatus().name(),
                candidate.getViralityScore(),
                candidate.getAudienceFitScore(),
                candidate.getFreshnessScore(),
                candidate.getTopicRelevanceScore(),
                candidate.getTransformationPotentialScore(),
                candidate.getNoveltyScore(),
                candidate.getRiskPenalty(),
                candidate.getOpportunityScore(),
                candidate.getAnalyzedAt(),
                candidate.getCreatedAt()
        );
    }
}