package com.yatharth.contentplatform.publication.service;

import com.google.api.client.http.InputStreamContent;
import com.google.api.services.youtube.YouTube;
import com.google.api.services.youtube.model.Video;
import com.google.api.services.youtube.model.VideoSnippet;
import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.repository.ScriptRepository;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;
import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;
import com.yatharth.contentplatform.publication.repository.PublicationRepository;
import com.yatharth.contentplatform.youtube.auth.YouTubeOAuthService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

@Service
@RequiredArgsConstructor
public class YouTubePublicationService {

    private final PublicationRepository publicationRepository;
    private final ScriptRepository scriptRepository;
    private final YouTubeOAuthService youTubeOAuthService;

    @Transactional
    public Publication upload(Long videoId) {

        Publication publication =
                publicationRepository.findByVideoId(videoId)
                        .orElseThrow(() ->
                                new IllegalArgumentException(
                                        "Publication not found for video: "
                                                + videoId
                                )
                        );

        if (publication.getStatus() != PublicationStatus.APPROVED) {
            throw new IllegalStateException(
                    "Video must be approved before upload"
            );
        }

        if (publication.getVideo().getStatus()
                != VideoStatus.PUBLISH_READY) {

            throw new IllegalStateException(
                    "Video is not ready for publication"
            );
        }

        if (publication.getYoutubeVideoId() != null) {
            throw new IllegalStateException(
                    "Video has already been uploaded to YouTube"
            );
        }

        Path videoPath =
                Path.of(publication.getVideo().getFilePath());

        if (!Files.exists(videoPath)) {
            throw new IllegalStateException(
                    "Video file not found: " + videoPath
            );
        }

        Long ideaId =
                publication.getVideo()
                        .getIdea()
                        .getId();

        Script script =
                scriptRepository
                        .findFirstByIdeaIdOrderByCreatedAtDesc(ideaId)
                        .orElseThrow(() ->
                                new IllegalStateException(
                                        "No script found for idea: "
                                                + ideaId
                                )
                        );

        String title = script.getTitle();

        String description = buildDescription(script);

        publication.setStatus(PublicationStatus.UPLOADING);
        publication.setErrorMessage(null);

        publicationRepository.save(publication);

        try {

            YouTube youtube =
                    youTubeOAuthService.getYouTubeClient();

            Video youtubeVideo = new Video();

            VideoSnippet snippet = new VideoSnippet();

            snippet.setTitle(title);
            snippet.setDescription(description);
            snippet.setCategoryId("28");

            snippet.setTags(
                    List.of(
                            "technology",
                            "AI",
                            "artificial intelligence",
                            "shorts"
                    )
            );

            youtubeVideo.setSnippet(snippet);

            com.google.api.services.youtube.model.VideoStatus
                    youtubeStatus =
                    new com.google.api.services.youtube.model.VideoStatus();

            youtubeStatus.setPrivacyStatus("private");

            youtubeVideo.setStatus(youtubeStatus);

            InputStreamContent mediaContent =
                    new InputStreamContent(
                            "video/mp4",
                            Files.newInputStream(videoPath)
                    );

            mediaContent.setLength(Files.size(videoPath));

            YouTube.Videos.Insert request =
                    youtube.videos()
                            .insert(
                                    List.of("snippet", "status"),
                                    youtubeVideo,
                                    mediaContent
                            );

            Video uploadedVideo =
                    request.execute();

            if (uploadedVideo == null
                    || uploadedVideo.getId() == null) {

                throw new IllegalStateException(
                        "YouTube upload completed without a video ID"
                );
            }

            String youtubeVideoId =
                    uploadedVideo.getId();

            publication.setYoutubeVideoId(
                    youtubeVideoId
            );

            publication.setYoutubeUrl(
                    "https://www.youtube.com/watch?v="
                            + youtubeVideoId
            );

            publication.setPrivacyStatus("private");

            publication.setStatus(
                    PublicationStatus.PUBLISHED
            );

            return publicationRepository.save(
                    publication
            );

        } catch (Exception exception) {

            publication.setStatus(
                    PublicationStatus.FAILED
            );

            publication.setErrorMessage(
                    exception.getMessage()
            );

            publicationRepository.save(publication);

            throw new IllegalStateException(
                    "YouTube upload failed",
                    exception
            );
        }
    }

    @Transactional
    public Publication uploadPublication(Long publicationId) {

        Publication publication =
                publicationRepository.findById(publicationId)
                        .orElseThrow(() ->
                                new IllegalArgumentException(
                                        "Publication not found: "
                                                + publicationId
                                )
                        );

        return upload(
                publication.getVideo().getId()
        );
    }

    private String buildDescription(Script script) {

        StringBuilder description =
                new StringBuilder();

        if (script.getHook() != null
                && !script.getHook().isBlank()) {

            description
                    .append(script.getHook())
                    .append("\n\n");
        }

        if (script.getBody() != null
                && !script.getBody().isBlank()) {

            description
                    .append(script.getBody())
                    .append("\n\n");
        }

        if (script.getCallToAction() != null
                && !script.getCallToAction().isBlank()) {

            description
                    .append(script.getCallToAction());
        }

        return description.toString().trim();
    }
}