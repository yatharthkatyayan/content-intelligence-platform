package com.yatharth.contentplatform.publication.entity;

import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(name = "publications")
@Getter
@Setter
@NoArgsConstructor
public class Publication {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @OneToOne(fetch = FetchType.EAGER)
    @JoinColumn(name = "video_id", unique = true)
    private Video video;

    @OneToOne(fetch = FetchType.EAGER)
    @JoinColumn(name = "media_job_id", unique = true)
    private MediaProcessingJob mediaJob;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 30)
    private PublicationStatus status;

    @Column(name = "youtube_video_id", length = 50)
    private String youtubeVideoId;

    @Column(name = "youtube_url", length = 255)
    private String youtubeUrl;

    @Column(name = "privacy_status", length = 20)
    private String privacyStatus;

    @Column(name = "final_title", length = 100)
    private String finalTitle;

    @Column(name = "final_description", columnDefinition = "TEXT")
    private String finalDescription;

    @Column(name = "final_tags", columnDefinition = "TEXT")
    private String finalTags;

    @Column(name = "proposed_publish_at")
    private Instant proposedPublishAt;

    @Column(name = "queued_at")
    private Instant queuedAt;

    @Column(name = "uploaded_at")
    private Instant uploadedAt;

    @Column(name = "approved_at")
    private Instant approvedAt;

    @Column(name = "scheduled_at")
    private Instant scheduledAt;

    @Column(name = "published_at")
    private Instant publishedAt;

    @Column(name = "next_attempt_at")
    private Instant nextAttemptAt;

    @Column(name = "last_attempt_at")
    private Instant lastAttemptAt;

    @Column(name = "retry_count", nullable = false)
    private Integer retryCount;

    @Column(name = "error_message", columnDefinition = "TEXT")
    private String errorMessage;

    @Column(nullable = false)
    private Instant createdAt;

    @Column(nullable = false)
    private Instant updatedAt;

    @PrePersist
    protected void onCreate() {
        Instant now = Instant.now();

        createdAt = now;
        updatedAt = now;

        if (status == null) {
            status = PublicationStatus.PENDING_UPLOAD;
        }

        if (queuedAt == null) {
            queuedAt = now;
        }

        if (nextAttemptAt == null
                && status == PublicationStatus.PENDING_UPLOAD) {
            nextAttemptAt = now;
        }

        if (retryCount == null) {
            retryCount = 0;
        }

        validateTarget();
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = Instant.now();
        validateTarget();
    }

    public String resolveFilePath() {
        if (video != null) {
            return video.getFilePath();
        }

        if (mediaJob != null) {
            return mediaJob.getOutputFilePath();
        }

        return null;
    }

    public String resolveTargetLabel() {
        if (video != null) {
            return video.getTitle();
        }

        if (mediaJob != null
                && mediaJob.getCandidateKey() != null
                && !mediaJob.getCandidateKey().isBlank()) {
            return mediaJob.getCandidateKey();
        }

        return "publication-" + (id == null ? "pending" : id);
    }

    private void validateTarget() {
        boolean hasVideo = video != null;
        boolean hasMediaJob = mediaJob != null;

        if (hasVideo == hasMediaJob) {
            throw new IllegalStateException(
                    "Publication must reference exactly one output target"
            );
        }
    }
}
