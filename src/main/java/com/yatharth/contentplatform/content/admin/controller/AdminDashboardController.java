package com.yatharth.contentplatform.content.admin.controller;

import com.yatharth.contentplatform.content.admin.dto.AdminIdeaResponse;
import com.yatharth.contentplatform.content.admin.dto.AdminPublicationResponse;
import com.yatharth.contentplatform.content.admin.dto.AdminVideoResponse;
import com.yatharth.contentplatform.content.admin.dto.DashboardOverviewResponse;
import com.yatharth.contentplatform.content.admin.service.AdminDashboardService;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.pipeline.ProductionJobLogResponse;
import com.yatharth.contentplatform.content.pipeline.ProductionJobLogService;
import com.yatharth.contentplatform.content.pipeline.ProductionJobStatus;
import com.yatharth.contentplatform.content.pipeline.dto.ProductionJobResponse;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/admin")
@RequiredArgsConstructor
public class AdminDashboardController {

    private final AdminDashboardService adminDashboardService;
    private final ProductionJobLogService productionJobLogService;

    @GetMapping("/dashboard")
    public ResponseEntity<DashboardOverviewResponse> getDashboardOverview() {
        return ResponseEntity.ok(
                adminDashboardService.getDashboardOverview()
        );
    }

    @GetMapping("/production")
    public ResponseEntity<List<ProductionJobResponse>> getProductionJobs(
            @RequestParam(required = false) ProductionJobStatus status
    ) {
        return ResponseEntity.ok(
                adminDashboardService.getProductionJobs(status)
        );
    }

    @GetMapping("/production/{jobId}")
    public ResponseEntity<ProductionJobResponse> getProductionJob(
            @PathVariable Long jobId
    ) {
        return ResponseEntity.ok(
                adminDashboardService.getProductionJob(jobId)
        );
    }

    @GetMapping("/ideas")
    public ResponseEntity<List<AdminIdeaResponse>> getIdeas(
            @RequestParam(required = false) IdeaStatus status
    ) {
        return ResponseEntity.ok(
                adminDashboardService.getIdeas(status)
        );
    }

    @GetMapping("/videos")
    public ResponseEntity<List<AdminVideoResponse>> getVideos(
            @RequestParam(required = false) VideoStatus status
    ) {
        return ResponseEntity.ok(
                adminDashboardService.getVideos(status)
        );
    }


    @GetMapping("/publications")
    public ResponseEntity<List<AdminPublicationResponse>> getPublications(
            @RequestParam(required = false) PublicationStatus status
    ) {
        return ResponseEntity.ok(
                adminDashboardService.getPublications(status)
        );
    }


    @GetMapping("/{jobId}/logs")
    public List<ProductionJobLogResponse> getLogs(
            @PathVariable Long jobId
    ) {
        return productionJobLogService.getLogs(jobId);
    }



}