package com.yatharth.contentplatform.content.video.media.notification;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.Instant;

@Service
@RequiredArgsConstructor
public class MediaJobNotificationOutboxService {

    private final MediaJobNotificationEventRepository repository;
    private final MediaJobNotificationProperties properties;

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

        MediaJobNotificationEvent event = new MediaJobNotificationEvent();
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

        repository.save(event);
    }
}
