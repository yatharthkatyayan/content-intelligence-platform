package com.yatharth.contentplatform.content.admin.anime.controller;

import com.yatharth.contentplatform.content.admin.anime.dto.AdminAnimeEpisodeDetailResponse;
import com.yatharth.contentplatform.content.admin.anime.dto.AdminAnimeEpisodeSummaryResponse;
import com.yatharth.contentplatform.content.admin.anime.dto.AdminAnimeEpisodeState;
import com.yatharth.contentplatform.content.admin.anime.dto.AdminAnimeOverviewResponse;
import com.yatharth.contentplatform.content.admin.anime.dto.AdminGeneratedVideoReviewRequest;
import com.yatharth.contentplatform.content.admin.anime.service.AdminAnimeService;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobResponse;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationTestResponse;
import com.yatharth.contentplatform.content.video.media.artifact.RenderedShortAccessResponse;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowStage;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowStatus;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/v1/admin/anime")
@RequiredArgsConstructor
public class AdminAnimeController {

    private final AdminAnimeService adminAnimeService;

    @GetMapping("/overview")
    public ResponseEntity<AdminAnimeOverviewResponse> getOverview() {
        return ResponseEntity.ok(adminAnimeService.getOverview());
    }

    @GetMapping("/episodes")
    public ResponseEntity<List<AdminAnimeEpisodeSummaryResponse>> getEpisodes(
            @RequestParam(required = false) AnimeEpisodeWorkflowStatus status,
            @RequestParam(required = false) AnimeEpisodeWorkflowStage stage,
            @RequestParam(required = false) AdminAnimeEpisodeState state
    ) {
        return ResponseEntity.ok(
                adminAnimeService.getEpisodes(status, stage, state)
        );
    }

    @GetMapping("/episodes/{sourceContentId}")
    public ResponseEntity<AdminAnimeEpisodeDetailResponse> getEpisode(
            @PathVariable Long sourceContentId
    ) {
        return ResponseEntity.ok(
                adminAnimeService.getEpisode(sourceContentId)
        );
    }

    @GetMapping("/media-jobs")
    public ResponseEntity<List<MediaProcessingJobResponse>> getMediaJobs(
            @RequestParam(required = false) MediaProcessingJobStatus status,
            @RequestParam(required = false) Long sourceContentId
    ) {
        return ResponseEntity.ok(
                adminAnimeService.getCreativeMediaJobs(status, sourceContentId)
        );
    }

    @PostMapping("/generated-videos/rendered-access")
    public ResponseEntity<RenderedShortAccessResponse> ensureGeneratedVideoAccess(
            @RequestBody AdminGeneratedVideoReviewRequest request
    ) {
        return ResponseEntity.ok(
                adminAnimeService.ensureGeneratedVideoAccess(
                        request.outputFileName(),
                        request.durationSeconds()
                )
        );
    }

    @PostMapping("/media-jobs/{mediaJobId}/rendered-access")
    public ResponseEntity<RenderedShortAccessResponse> ensureRenderedShortAccess(
            @PathVariable Long mediaJobId
    ) {
        return ResponseEntity.ok(
                adminAnimeService.ensureRenderedShortAccess(mediaJobId)
        );
    }

    @GetMapping("/media-jobs/{mediaJobId}/rendered-access")
    public ResponseEntity<RenderedShortAccessResponse> getRenderedShortAccess(
            @PathVariable Long mediaJobId
    ) {
        return ResponseEntity.ok(
                adminAnimeService.getRenderedShortAccess(mediaJobId)
        );
    }

    @PostMapping("/media-jobs/{mediaJobId}/notifications/test")
    public ResponseEntity<MediaJobNotificationTestResponse> testMediaJobNotification(
            @PathVariable Long mediaJobId
    ) {
        return ResponseEntity.ok(
                adminAnimeService.enqueueMediaJobNotificationTest(mediaJobId)
        );
    }

    @GetMapping("/media-jobs/{mediaJobId}")
    public ResponseEntity<MediaProcessingJobResponse> getMediaJob(
            @PathVariable Long mediaJobId
    ) {
        return ResponseEntity.ok(
                adminAnimeService.getCreativeMediaJob(mediaJobId)
        );
    }
}
