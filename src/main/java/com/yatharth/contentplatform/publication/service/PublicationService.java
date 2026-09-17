package com.yatharth.contentplatform.publication.service;

import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;
import com.yatharth.contentplatform.content.video.repository.VideoRepository;
import com.yatharth.contentplatform.publication.dto.PublicationResponse;
import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;
import com.yatharth.contentplatform.publication.repository.PublicationRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class PublicationService {

    private final PublicationRepository publicationRepository;
    private final VideoRepository videoRepository;

    @Transactional
    public Publication createForVideo(Long videoId) {

        Publication existing =
                publicationRepository.findByVideoId(videoId)
                        .orElse(null);

        if (existing != null) {
            return existing;
        }

        Video video =
                videoRepository.findById(videoId)
                        .orElseThrow(() ->
                                new IllegalArgumentException(
                                        "Video not found: " + videoId
                                )
                        );

        if (video.getStatus() != VideoStatus.PUBLISH_READY) {
            throw new IllegalStateException(
                    "Only PUBLISH_READY videos can be submitted "
                            + "for publication"
            );
        }

        Publication publication = new Publication();

        publication.setVideo(video);
        publication.setStatus(
                PublicationStatus.PENDING_APPROVAL
        );

        return publicationRepository.save(publication);
    }

    @Transactional
    public Publication approve(Long publicationId) {

        Publication publication =
                publicationRepository.findById(publicationId)
                        .orElseThrow(() ->
                                new IllegalArgumentException(
                                        "Publication not found: "
                                                + publicationId
                                )
                        );

        if (publication.getStatus()
                != PublicationStatus.PENDING_APPROVAL) {

            throw new IllegalStateException(
                    "Only publications pending approval "
                            + "can be approved"
            );
        }

        publication.setStatus(
                PublicationStatus.APPROVED
        );

        return publicationRepository.save(publication);
    }

    @Transactional(readOnly = true)
    public Publication get(Long publicationId) {

        return publicationRepository.findById(publicationId)
                .orElseThrow(() ->
                        new IllegalArgumentException(
                                "Publication not found: "
                                        + publicationId
                        )
                );
    }

    @Transactional(readOnly = true)
    public PublicationResponse getResponse(Long publicationId) {

        Publication publication =
                publicationRepository.findById(publicationId)
                        .orElseThrow(() ->
                                new IllegalArgumentException(
                                        "Publication not found: "
                                                + publicationId
                                )
                        );

        return PublicationResponse.from(publication);
    }

}