package com.yatharth.contentplatform.content.video.media.notification;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.List;

@Service
@RequiredArgsConstructor
public class MediaJobNotificationOutboxService {

    private final MediaJobNotificationEventRepository repository;
    private final MediaJobNotificationProperties properties;
    private final ObjectMapper objectMapper;

    public MediaJobNotificationEvent recordTestNotification(
            MediaProcessingJob job
    ) {
        if (!properties.enabled()) {
            throw new IllegalStateException(
                    "Media job notifications are disabled"
            );
        }
        if (job == null || job.getId() == null || job.getStatus() == null) {
            throw new IllegalArgumentException(
                    "Persisted media job with status is required"
            );
        }

        MediaJobNotificationEvent event = snapshot(
                job,
                job.getStatus(),
                job.getStatus()
        );
        return repository.save(event);
    }

    public MediaJobNotificationEvent recordPlatformEvent(
            PlatformNotificationRequest request
    ) {
        if (!properties.enabled()) {
            return null;
        }
        if (request == null || request.notificationKind() == null) {
            throw new IllegalArgumentException(
                    "notificationKind is required"
            );
        }
        if (request.notificationKind() == PlatformNotificationKind.MEDIA_JOB) {
            throw new IllegalArgumentException(
                    "MEDIA_JOB notifications must use the media job lifecycle"
            );
        }

        String sourceSystem = trimToNull(request.sourceSystem());
        String taskId = trimToNull(request.taskId());
        String taskStatus = upperTrimToNull(request.taskStatus());

        if (request.notificationKind() == PlatformNotificationKind.TASK) {
            if (sourceSystem == null || taskId == null
                    || trimToNull(request.taskType()) == null
                    || taskStatus == null) {
                throw new IllegalArgumentException(
                        "TASK notifications require sourceSystem, taskId, taskType and taskStatus"
                );
            }
        }

        if (sourceSystem != null && taskId != null && taskStatus != null) {
            MediaJobNotificationEvent existing = repository
                    .findFirstBySourceSystemAndTaskIdAndTaskStatus(
                            sourceSystem,
                            taskId,
                            taskStatus
                    )
                    .orElse(null);
            if (existing != null) {
                return existing;
            }
        }

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setNotificationKind(request.notificationKind());
        event.setSourceSystem(sourceSystem);
        event.setTaskId(taskId);
        event.setTaskType(trimToNull(request.taskType()));
        event.setTaskStatus(taskStatus);
        event.setTitle(trimToNull(request.title()));
        event.setMessage(trimToNull(request.message()));
        event.setElapsedSeconds(request.elapsedSeconds());
        event.setActionLabel(trimToNull(request.actionLabel()));
        event.setActionUrl(trimToNull(request.actionUrl()));
        event.setMetadataJson(serializeMetadata(request));
        event.setDeliveryStatus(MediaJobNotificationDeliveryStatus.PENDING);
        event.setDeliveryAttemptCount(0);
        event.setOccurredAt(Instant.now());

        return repository.save(event);
    }

    public PlatformNotificationStatusResponse status() {
        List<MediaJobNotificationDeliveryStatus> undelivered =
                List.of(
                        MediaJobNotificationDeliveryStatus.PENDING,
                        MediaJobNotificationDeliveryStatus.RETRY
                );
        List<MediaJobNotificationDeliveryStatus> problems =
                List.of(
                        MediaJobNotificationDeliveryStatus.RETRY,
                        MediaJobNotificationDeliveryStatus.FAILED
                );

        MediaJobNotificationEvent oldestUndelivered = repository
                .findFirstByDeliveryStatusInOrderByCreatedAtAsc(undelivered)
                .orElse(null);
        MediaJobNotificationEvent latestProblem = repository
                .findFirstByDeliveryStatusInOrderByUpdatedAtDesc(problems)
                .orElse(null);

        return new PlatformNotificationStatusResponse(
                properties.enabled(),
                properties.provider(),
                configured(properties.telegramBotToken()),
                configured(properties.telegramChatId()),
                repository.countByDeliveryStatus(
                        MediaJobNotificationDeliveryStatus.PENDING
                ),
                repository.countByDeliveryStatus(
                        MediaJobNotificationDeliveryStatus.RETRY
                ),
                repository.countByDeliveryStatus(
                        MediaJobNotificationDeliveryStatus.FAILED
                ),
                repository.countByDeliveryStatus(
                        MediaJobNotificationDeliveryStatus.DELIVERED
                ),
                oldestUndelivered == null
                        ? null
                        : oldestUndelivered.getId(),
                oldestUndelivered == null
                        ? null
                        : oldestUndelivered.getCreatedAt(),
                latestProblem == null
                        ? null
                        : latestProblem.getId(),
                latestProblem == null
                        ? null
                        : latestProblem.getDeliveryStatus().name(),
                latestProblem == null
                        ? null
                        : latestProblem.getDeliveryAttemptCount(),
                latestProblem == null
                        ? null
                        : latestProblem.getLastDeliveryError()
        );
    }

    public PlatformNotificationEventStatusResponse eventStatus(long eventId) {
        MediaJobNotificationEvent event = repository.findById(eventId)
                .orElseThrow(() -> new IllegalArgumentException(
                        "Notification event not found: " + eventId
                ));

        return new PlatformNotificationEventStatusResponse(
                event.getId(),
                event.getNotificationKind(),
                event.getSourceSystem(),
                event.getTitle(),
                event.getDeliveryStatus() == null
                        ? null
                        : event.getDeliveryStatus().name(),
                event.getDeliveryAttemptCount(),
                event.getNextAttemptAt(),
                event.getLastDeliveryError(),
                event.getCreatedAt(),
                event.getDeliveredAt()
        );
    }

    public void recordStatusTransition(
            MediaProcessingJob job,
            MediaProcessingJobStatus previousStatus
    ) {
        if (!properties.enabled() || job == null || job.getId() == null) {
            return;
        }

        MediaProcessingJobStatus nextStatus = job.getStatus();
        if (nextStatus == null || nextStatus == previousStatus) {
            return;
        }

        repository.save(
                snapshot(job, previousStatus, nextStatus)
        );
    }

    private MediaJobNotificationEvent snapshot(
            MediaProcessingJob job,
            MediaProcessingJobStatus previousStatus,
            MediaProcessingJobStatus nextStatus
    ) {
        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
        event.setNotificationKind(PlatformNotificationKind.MEDIA_JOB);
        event.setMediaJobId(job.getId());
        event.setJobType(job.getJobType());
        event.setSourceContentId(job.getSourceContentId());
        event.setCandidateKey(job.getCandidateKey());
        event.setFromStatus(previousStatus);
        event.setToStatus(nextStatus);
        event.setJobRetryCount(
                job.getRetryCount() == null ? 0 : job.getRetryCount()
        );
        event.setOutputFilePath(job.getOutputFilePath());
        event.setDurationSeconds(job.getDurationSeconds());
        event.setErrorMessage(job.getErrorMessage());
        event.setDeliveryStatus(MediaJobNotificationDeliveryStatus.PENDING);
        event.setDeliveryAttemptCount(0);
        event.setOccurredAt(Instant.now());
        return event;
    }
    private String serializeMetadata(
            PlatformNotificationRequest request
    ) {
        if (request.metadata() == null || request.metadata().isEmpty()) {
            return null;
        }
        try {
            return objectMapper.writeValueAsString(request.metadata());
        } catch (JsonProcessingException exception) {
            throw new IllegalArgumentException(
                    "Notification metadata could not be serialized",
                    exception
            );
        }
    }

    private boolean configured(String value) {
        return value != null && !value.isBlank();
    }

    private String trimToNull(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }

    private String upperTrimToNull(String value) {
        String trimmed = trimToNull(value);
        return trimmed == null ? null : trimmed.toUpperCase();
    }

}
