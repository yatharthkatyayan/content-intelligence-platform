package com.yatharth.contentplatform.publication.controller;

import com.yatharth.contentplatform.publication.dto.PublicationPrepareRequest;
import com.yatharth.contentplatform.publication.dto.PublicationReviewScheduleRequest;
import com.yatharth.contentplatform.publication.dto.PublicationResponse;
import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.service.PublicationService;
import com.yatharth.contentplatform.publication.service.YouTubeReleasePlanningService;
import com.yatharth.contentplatform.publication.service.PublicationReviewMetadataService;
import com.yatharth.contentplatform.publication.service.PublicationReviewSchedulingService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/publications")
@RequiredArgsConstructor
public class PublicationController {

    private final PublicationService publicationService;
    private final YouTubeReleasePlanningService youTubeReleasePlanningService;
    private final PublicationReviewMetadataService publicationReviewMetadataService;
    private final PublicationReviewSchedulingService publicationReviewSchedulingService;

    @PostMapping("/videos/{videoId}")
    public PublicationResponse createVideoPublication(
            @PathVariable Long videoId
    ) {
        Publication publication =
                publicationService.createForVideo(videoId);

        return PublicationResponse.from(publication);
    }

    @PostMapping("/media-jobs/{mediaJobId}")
    public PublicationResponse createMediaJobPublication(
            @PathVariable Long mediaJobId
    ) {
        Publication publication =
                publicationService.createForMediaJob(mediaJobId);

        return PublicationResponse.from(publication);
    }

    /**
     * Fresh watchtime-by-country planning only; never mutates a video.
     */
    @GetMapping("/scheduling/recommendations")
    public java.util.Map<String, Object> schedulingRecommendations(
            @RequestParam(defaultValue = "28") int days,
            @RequestParam(defaultValue = "3") int count
    ) {
        return youTubeReleasePlanningService.recommend(days, count);
    }

    @GetMapping("/queue/unlisted")
    public List<PublicationResponse> unlistedQueue() {
        return publicationService.getUnlistedQueue();
    }

    @PostMapping("/{publicationId}/prepare")
    public PublicationResponse prepare(
            @PathVariable Long publicationId,
            @Valid @RequestBody PublicationPrepareRequest request
    ) {
        return publicationService.prepareForPublishing(
                publicationId,
                request
        );
    }

    @PostMapping("/{publicationId}/review-metadata")
    public PublicationResponse applyReviewMetadata(
            @PathVariable Long publicationId,
            @Valid @RequestBody PublicationPrepareRequest request
    ) {
        return publicationReviewMetadataService.applyToUnlisted(
                publicationId,
                request
        );
    }

    @PostMapping("/{publicationId}/schedule-review")
    public PublicationResponse scheduleApprovedReview(
            @PathVariable Long publicationId,
            @Valid @RequestBody PublicationReviewScheduleRequest request
    ) {
        return publicationReviewSchedulingService.schedule(
                publicationId,
                request.mediaJobId(),
                request.youtubeVideoId(),
                request.publishAt()
        );
    }

    @GetMapping("/{publicationId}/youtube-schedule")
    public java.util.Map<String, Object> youtubeSchedule(
            @PathVariable Long publicationId
    ) {
        return publicationReviewSchedulingService.liveStatus(publicationId);
    }

    @PostMapping("/{publicationId}/approve")
    public PublicationResponse approve(
            @PathVariable Long publicationId
    ) {
        return publicationService.approve(publicationId);
    }

    @PostMapping("/{publicationId}/retry")
    public PublicationResponse retry(
            @PathVariable Long publicationId
    ) {
        return publicationService.retryFailed(publicationId);
    }

    @GetMapping("/{publicationId}")
    public PublicationResponse get(
            @PathVariable Long publicationId
    ) {
        return publicationService.getResponse(publicationId);
    }
}
