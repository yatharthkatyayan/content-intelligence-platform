package com.yatharth.contentplatform.content.video.media.notification;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;

public record MediaJobNotificationTestResponse(
        Long eventId,
        Long mediaJobId,
        MediaProcessingJobStatus jobStatus,
        MediaJobNotificationDeliveryStatus deliveryStatus
) {
    public static MediaJobNotificationTestResponse from(
            MediaJobNotificationEvent event
    ) {
        return new MediaJobNotificationTestResponse(
                event.getId(),
                event.getMediaJobId(),
                event.getToStatus(),
                event.getDeliveryStatus()
        );
    }
}
