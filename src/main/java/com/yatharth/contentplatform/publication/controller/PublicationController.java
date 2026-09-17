package com.yatharth.contentplatform.publication.controller;

import com.yatharth.contentplatform.publication.dto.PublicationResponse;
import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.service.PublicationService;
import com.yatharth.contentplatform.publication.service.YouTubePublicationService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/publications")
@RequiredArgsConstructor
public class PublicationController {

    private final PublicationService publicationService;
    private final YouTubePublicationService youTubePublicationService;

    @PostMapping("/videos/{videoId}")
    public PublicationResponse createPublication(
            @PathVariable Long videoId
    ) {

        Publication publication =
                publicationService.createForVideo(videoId);

        return PublicationResponse.from(publication);
    }

    @PostMapping("/{publicationId}/approve")
    public PublicationResponse approve(
            @PathVariable Long publicationId
    ) {

        Publication publication =
                publicationService.approve(publicationId);

        return PublicationResponse.from(publication);
    }

    @PostMapping("/{publicationId}/upload")
    public PublicationResponse upload(
            @PathVariable Long publicationId,
            @RequestParam String title,
            @RequestParam(defaultValue = "") String description
    ) {

        Publication uploaded =
                youTubePublicationService.uploadPublication(
                        publicationId,
                        title,
                        description
                );

        return PublicationResponse.from(uploaded);
    }

    @GetMapping("/{publicationId}")
    public PublicationResponse get(
            @PathVariable Long publicationId
    ) {

        return publicationService.getResponse(publicationId);
    }
}