package com.yatharth.contentplatform.publication.service;

import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobRepository;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.repository.VideoRepository;
import com.yatharth.contentplatform.publication.dto.PublicationPrepareRequest;
import com.yatharth.contentplatform.publication.dto.PublicationResponse;
import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;
import com.yatharth.contentplatform.publication.repository.PublicationRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.List;

@Service
@RequiredArgsConstructor
public class PublicationService {

    private final PublicationRepository publicationRepository;
    private final VideoRepository videoRepository;
    private final MediaProcessingJobRepository mediaProcessingJobRepository;

    @Value("${content.publication.retry.max-attempts:3}")
    private int maxAttempts;

    @Value("${content.publication.retry.base-delay-seconds:60}")
    private long retryBaseDelaySeconds;

    @Value("${content.publication.youtube-write-enabled:false}")
    private boolean youtubeWriteEnabled;

    @Value("${content.publication.review-only-media-job-id:0}")
    private long reviewOnlyMediaJobId;

    @Transactional
    public Publication createForVideo(Long videoId) {
        requireWriteEnabled();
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
                    "Only PUBLISH_READY videos can enter the publication queue"
            );
        }

        Publication publication = new Publication();
        publication.setVideo(video);
        initializeQueueState(publication);

        return publicationRepository.save(publication);
    }

    @Transactional
    public Publication createForMediaJob(Long mediaJobId) {
        if (!youtubeWriteEnabled
                && !ReviewOnlyUploadPolicy.permits(
                        reviewOnlyMediaJobId, mediaJobId)) {
            requireWriteEnabled();
        }
        Publication existing =
                publicationRepository.findByMediaJobId(mediaJobId)
                        .orElse(null);

        if (existing != null) {
            return existing;
        }

        MediaProcessingJob mediaJob =
                mediaProcessingJobRepository.findById(mediaJobId)
                        .orElseThrow(() ->
                                new IllegalArgumentException(
                                        "Media job not found: " + mediaJobId
                                )
                        );

        if (mediaJob.getStatus() != MediaProcessingJobStatus.COMPLETED) {
            throw new IllegalStateException(
                    "Only COMPLETED media jobs can enter the publication queue"
            );
        }

        if (mediaJob.getOutputFilePath() == null
                || mediaJob.getOutputFilePath().isBlank()) {
            throw new IllegalStateException(
                    "Completed media job has no output file: " + mediaJobId
            );
        }

        Publication publication = new Publication();
        publication.setMediaJob(mediaJob);
        initializeQueueState(publication);

        return publicationRepository.save(publication);
    }

    @Transactional(readOnly = true)
    public Publication get(Long publicationId) {
        return publicationRepository.findById(publicationId)
                .orElseThrow(() ->
                        new IllegalArgumentException(
                                "Publication not found: " + publicationId
                        )
                );
    }

    @Transactional(readOnly = true)
    public PublicationResponse getResponse(Long publicationId) {
        return PublicationResponse.from(getRequired(publicationId));
    }

    @Transactional(readOnly = true)
    public List<PublicationResponse> getUnlistedQueue() {
        return publicationRepository
                .findByStatusOrderByCreatedAtAsc(
                        PublicationStatus.YOUTUBE_UNLISTED
                )
                .stream()
                .map(PublicationResponse::from)
                .toList();
    }

    @Transactional
    public PublicationResponse prepareForPublishing(
            Long publicationId,
            PublicationPrepareRequest request
    ) {
        Publication publication = getRequired(publicationId);

        if (publication.getStatus() != PublicationStatus.YOUTUBE_UNLISTED
                && publication.getStatus() != PublicationStatus.READY_FOR_PUBLISHING) {
            throw new IllegalStateException(
                    "Only unlisted publications can be prepared for publishing"
            );
        }

        if (publication.getYoutubeVideoId() == null
                || publication.getYoutubeVideoId().isBlank()) {
            throw new IllegalStateException(
                    "Publication has not been uploaded to YouTube"
            );
        }

        String title = request.title().trim();
        String description =
                request.description() == null
                        ? ""
                        : request.description().trim();

        List<String> tags =
                request.tags() == null
                        ? List.of()
                        : request.tags().stream()
                                .filter(tag -> tag != null && !tag.isBlank())
                                .map(String::trim)
                                .distinct()
                                .toList();

        int totalTagCharacters =
                tags.stream()
                        .mapToInt(String::length)
                        .sum();

        if (totalTagCharacters > 450) {
            throw new IllegalArgumentException(
                    "YouTube tags exceed the safe 450-character limit"
            );
        }

        publication.setFinalTitle(title);
        publication.setFinalDescription(description);
        publication.setFinalTags(String.join("\n", tags));
        publication.setProposedPublishAt(request.publishAt());
        publication.setStatus(PublicationStatus.READY_FOR_PUBLISHING);
        publication.setApprovedAt(null);
        publication.setRetryCount(0);
        publication.setNextAttemptAt(null);
        publication.setErrorMessage(null);

        return PublicationResponse.from(
                publicationRepository.save(publication)
        );
    }

    @Transactional
    public PublicationResponse approve(Long publicationId) {
        requireWriteEnabled();
        Publication publication = getRequired(publicationId);

        if (publication.getStatus()
                != PublicationStatus.READY_FOR_PUBLISHING) {
            throw new IllegalStateException(
                    "Only READY_FOR_PUBLISHING publications can be approved"
            );
        }

        if (publication.getFinalTitle() == null
                || publication.getFinalTitle().isBlank()) {
            throw new IllegalStateException(
                    "Final YouTube metadata must be prepared before approval"
            );
        }

        Instant now = Instant.now();

        publication.setStatus(PublicationStatus.APPROVED);
        publication.setApprovedAt(now);
        publication.setNextAttemptAt(now);
        publication.setRetryCount(0);
        publication.setErrorMessage(null);

        return PublicationResponse.from(
                publicationRepository.save(publication)
        );
    }

    @Transactional
    public PublicationResponse retryFailed(Long publicationId) {
        requireWriteEnabled();
        Publication publication = getRequired(publicationId);

        if (publication.getStatus() != PublicationStatus.FAILED) {
            throw new IllegalStateException(
                    "Only FAILED publications can be retried"
            );
        }

        PublicationStatus retryStatus;

        if (publication.getYoutubeVideoId() == null
                || publication.getYoutubeVideoId().isBlank()) {
            retryStatus = PublicationStatus.PENDING_UPLOAD;
        } else if (publication.getApprovedAt() != null
                && publication.getFinalTitle() != null
                && !publication.getFinalTitle().isBlank()) {
            retryStatus = PublicationStatus.APPROVED;
        } else {
            retryStatus = PublicationStatus.YOUTUBE_UNLISTED;
        }

        publication.setStatus(retryStatus);
        publication.setRetryCount(0);
        publication.setNextAttemptAt(
                retryStatus == PublicationStatus.YOUTUBE_UNLISTED
                        ? null
                        : Instant.now()
        );
        publication.setErrorMessage(null);

        return PublicationResponse.from(
                publicationRepository.save(publication)
        );
    }

    @Transactional
    public PublicationUploadWork claimNextUpload() {
        Instant now = Instant.now();

        for (Publication publication :
                publicationRepository.findByStatusOrderByCreatedAtAsc(
                        PublicationStatus.PENDING_UPLOAD
                )) {

            if (!isDue(publication.getNextAttemptAt(), now)) {
                continue;
            }

            publication.setStatus(PublicationStatus.UPLOADING);
            publication.setLastAttemptAt(now);
            publication.setErrorMessage(null);

            publicationRepository.save(publication);

            return new PublicationUploadWork(
                    publication.getId(),
                    publication.resolveFilePath(),
                    buildPlaceholderTitle(publication),
                    publication.getMediaJob() == null
                            ? null
                            : publication.getMediaJob().getId()
            );
        }

        return null;
    }

    /**
     * Claims only the single media job explicitly authorized for a one-off
     * unlisted review upload. The global publishing switch stays OFF.
     */
    @Transactional
    public PublicationUploadWork claimReviewOnlyUpload(Long mediaJobId) {
        if (!ReviewOnlyUploadPolicy.permits(
                reviewOnlyMediaJobId, mediaJobId)) {
            return null;
        }

        Publication publication = publicationRepository
                .findByMediaJobId(mediaJobId)
                .orElse(null);

        if (publication == null
                || publication.getStatus() != PublicationStatus.PENDING_UPLOAD
                || !isDue(publication.getNextAttemptAt(), Instant.now())) {
            return null;
        }

        publication.setStatus(PublicationStatus.UPLOADING);
        publication.setLastAttemptAt(Instant.now());
        publication.setErrorMessage(null);
        publicationRepository.save(publication);

        return new PublicationUploadWork(
                publication.getId(),
                publication.resolveFilePath(),
                buildPlaceholderTitle(publication),
                mediaJobId
        );
    }

    @Transactional
    public PublicationFinalizeWork claimNextFinalization() {
        Instant now = Instant.now();

        for (Publication publication :
                publicationRepository.findByStatusOrderByCreatedAtAsc(
                        PublicationStatus.APPROVED
                )) {

            if (!isDue(publication.getNextAttemptAt(), now)) {
                continue;
            }

            publication.setStatus(PublicationStatus.FINALIZING);
            publication.setLastAttemptAt(now);
            publication.setErrorMessage(null);

            publicationRepository.save(publication);

            return new PublicationFinalizeWork(
                    publication.getId(),
                    publication.getYoutubeVideoId(),
                    publication.getFinalTitle(),
                    publication.getFinalDescription(),
                    parseTags(publication.getFinalTags()),
                    publication.getProposedPublishAt()
            );
        }

        return null;
    }

    @Transactional(readOnly = true)
    public List<ProcessingPublicationWork> getProcessingUploads() {
        return publicationRepository
                .findByStatusOrderByCreatedAtAsc(
                        PublicationStatus.YOUTUBE_PROCESSING
                )
                .stream()
                .filter(publication ->
                        publication.getYoutubeVideoId() != null
                                && !publication.getYoutubeVideoId().isBlank()
                )
                .map(publication ->
                        new ProcessingPublicationWork(
                                publication.getId(),
                                publication.getYoutubeVideoId()
                        )
                )
                .toList();
    }

    @Transactional(readOnly = true)
    public List<ScheduledPublicationWork> getScheduledDue(
            Instant now
    ) {
        return publicationRepository
                .findByStatusOrderByCreatedAtAsc(
                        PublicationStatus.SCHEDULED
                )
                .stream()
                .filter(publication ->
                        publication.getProposedPublishAt() != null
                                && !publication.getProposedPublishAt().isAfter(now)
                )
                .map(publication ->
                        new ScheduledPublicationWork(
                                publication.getId(),
                                publication.getYoutubeVideoId(),
                                publication.getProposedPublishAt()
                        )
                )
                .toList();
    }

    @Transactional
    public void markUploadSucceeded(
            Long publicationId,
            String youtubeVideoId,
            String youtubeUrl
    ) {
        Publication publication = getRequired(publicationId);

        if (publication.getStatus() != PublicationStatus.UPLOADING) {
            throw new IllegalStateException(
                    "Publication is not in UPLOADING state: " + publicationId
            );
        }

        publication.setYoutubeVideoId(youtubeVideoId);
        publication.setYoutubeUrl(youtubeUrl);
        publication.setPrivacyStatus("unlisted");
        publication.setStatus(PublicationStatus.YOUTUBE_PROCESSING);
        publication.setUploadedAt(Instant.now());
        publication.setRetryCount(0);
        publication.setNextAttemptAt(null);
        publication.setErrorMessage(null);

        publicationRepository.save(publication);
    }

    @Transactional
    public void markProcessingReady(
            Long publicationId,
            String privacyStatus
    ) {
        Publication publication = getRequired(publicationId);

        if (publication.getStatus()
                != PublicationStatus.YOUTUBE_PROCESSING) {
            return;
        }

        publication.setStatus(PublicationStatus.YOUTUBE_UNLISTED);
        publication.setPrivacyStatus(
                privacyStatus == null || privacyStatus.isBlank()
                        ? "unlisted"
                        : privacyStatus
        );
        publication.setNextAttemptAt(null);
        publication.setErrorMessage(null);

        publicationRepository.save(publication);
    }

    @Transactional
    public void markProcessingFailed(
            Long publicationId,
            String errorMessage
    ) {
        Publication publication = getRequired(publicationId);

        if (publication.getStatus()
                != PublicationStatus.YOUTUBE_PROCESSING) {
            return;
        }

        publication.setYoutubeVideoId(null);
        publication.setYoutubeUrl(null);
        publication.setPrivacyStatus(null);
        publication.setUploadedAt(null);

        scheduleFailure(
                publication,
                PublicationStatus.PENDING_UPLOAD,
                errorMessage
        );
    }

    @Transactional
    public void markUploadFailed(
            Long publicationId,
            String errorMessage
    ) {
        Publication publication = getRequired(publicationId);
        scheduleFailure(
                publication,
                PublicationStatus.PENDING_UPLOAD,
                errorMessage
        );
    }

    @Transactional
    public void markFinalized(
            Long publicationId,
            boolean scheduled,
            String privacyStatus
    ) {
        Publication publication = getRequired(publicationId);

        if (publication.getStatus() != PublicationStatus.FINALIZING) {
            throw new IllegalStateException(
                    "Publication is not in FINALIZING state: " + publicationId
            );
        }

        Instant now = Instant.now();

        publication.setPrivacyStatus(privacyStatus);
        publication.setRetryCount(0);
        publication.setNextAttemptAt(null);
        publication.setErrorMessage(null);

        if (scheduled) {
            publication.setStatus(PublicationStatus.SCHEDULED);
            publication.setScheduledAt(now);
        } else {
            publication.setStatus(PublicationStatus.PUBLISHED);
            publication.setPublishedAt(now);
        }

        publicationRepository.save(publication);
    }

    @Transactional
    public void markFinalizationFailed(
            Long publicationId,
            String errorMessage
    ) {
        Publication publication = getRequired(publicationId);
        scheduleFailure(
                publication,
                PublicationStatus.APPROVED,
                errorMessage
        );
    }

    /**
     * Persist only the exact schedule confirmed by YouTube for an explicitly
     * selected uploaded review video. Does not enqueue global finalization.
     */
    @Transactional
    public PublicationResponse markUserScheduledReview(
            Long publicationId,
            Long expectedMediaJobId,
            String expectedYoutubeVideoId,
            Instant publishAt
    ) {
        Publication publication = getRequired(publicationId);
        if (publication.getStatus() != PublicationStatus.READY_FOR_PUBLISHING
                || publication.getMediaJob() == null
                || !expectedMediaJobId.equals(publication.getMediaJob().getId())
                || !expectedYoutubeVideoId.equals(publication.getYoutubeVideoId())
                || publication.getApprovedAt() != null
                || publication.getPublishedAt() != null
                || publication.getScheduledAt() != null) {
            throw new IllegalStateException(
                    "Only the exact ready review publication can be scheduled"
            );
        }
        Instant now = Instant.now();
        publication.setProposedPublishAt(publishAt);
        publication.setPrivacyStatus("private");
        publication.setStatus(PublicationStatus.SCHEDULED);
        publication.setApprovedAt(now);
        publication.setScheduledAt(now);
        publication.setNextAttemptAt(null);
        publication.setErrorMessage(null);
        publication.setRetryCount(0);
        return PublicationResponse.from(publicationRepository.save(publication));
    }

    @Transactional
    public void markScheduledPublished(Long publicationId) {
        Publication publication = getRequired(publicationId);

        if (publication.getStatus() != PublicationStatus.SCHEDULED) {
            return;
        }

        publication.setStatus(PublicationStatus.PUBLISHED);
        publication.setPrivacyStatus("public");
        publication.setPublishedAt(Instant.now());
        publication.setErrorMessage(null);

        publicationRepository.save(publication);
    }

    private void initializeQueueState(Publication publication) {
        Instant now = Instant.now();

        publication.setStatus(PublicationStatus.PENDING_UPLOAD);
        publication.setQueuedAt(now);
        publication.setNextAttemptAt(now);
        publication.setRetryCount(0);
        publication.setErrorMessage(null);
    }

    private void requireWriteEnabled() {
        if (!youtubeWriteEnabled) {
            throw new IllegalStateException(
                    "YouTube publication writes are disabled during "
                            + "quality-validation mode"
            );
        }
    }

    private Publication getRequired(Long publicationId) {
        return publicationRepository.findById(publicationId)
                .orElseThrow(() ->
                        new IllegalArgumentException(
                                "Publication not found: " + publicationId
                        )
                );
    }

    private boolean isDue(
            Instant nextAttemptAt,
            Instant now
    ) {
        return nextAttemptAt == null
                || !nextAttemptAt.isAfter(now);
    }

    private void scheduleFailure(
            Publication publication,
            PublicationStatus retryStatus,
            String errorMessage
    ) {
        int attempts =
                (publication.getRetryCount() == null
                        ? 0
                        : publication.getRetryCount())
                        + 1;

        publication.setRetryCount(attempts);
        publication.setErrorMessage(normalizeError(errorMessage));

        if (attempts >= Math.max(1, maxAttempts)) {
            publication.setStatus(PublicationStatus.FAILED);
            publication.setNextAttemptAt(null);
        } else {
            long multiplier = 1L << Math.max(0, attempts - 1);
            long delaySeconds =
                    Math.max(1L, retryBaseDelaySeconds)
                            * multiplier;

            publication.setStatus(retryStatus);
            publication.setNextAttemptAt(
                    Instant.now().plusSeconds(delaySeconds)
            );
        }

        publicationRepository.save(publication);
    }

    private String buildPlaceholderTitle(
            Publication publication
    ) {
        return "Anime Moment Lab Review #"
                + publication.getId();
    }

    private List<String> parseTags(String value) {
        if (value == null || value.isBlank()) {
            return List.of();
        }

        return value.lines()
                .map(String::trim)
                .filter(tag -> !tag.isBlank())
                .toList();
    }

    private String normalizeError(String value) {
        if (value == null || value.isBlank()) {
            return "Unknown publication error";
        }

        return value.length() <= 4000
                ? value
                : value.substring(0, 4000);
    }
}
