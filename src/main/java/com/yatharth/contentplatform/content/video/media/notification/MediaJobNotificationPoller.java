package com.yatharth.contentplatform.content.video.media.notification;

import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.task.TaskExecutor;
import org.springframework.core.task.TaskRejectedException;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

@Service
@Slf4j
public class MediaJobNotificationPoller {

    private final MediaJobNotificationDispatcher dispatcher;
    private final TaskExecutor deliveryExecutor;
    private final int dispatchThreads;

    public MediaJobNotificationPoller(
            MediaJobNotificationDispatcher dispatcher,
            @Qualifier("notificationDeliveryExecutor")
            TaskExecutor deliveryExecutor,
            @Value("${content.media.notifications.dispatch-threads:4}")
            int dispatchThreads
    ) {
        this.dispatcher = dispatcher;
        this.deliveryExecutor = deliveryExecutor;
        this.dispatchThreads = Math.max(2, dispatchThreads);
    }

    @Scheduled(
            fixedRateString = "${content.media.notifications.poll-ms:2000}",
            scheduler = "notificationTaskScheduler"
    )
    public void dispatchAvailable() {
        for (int index = 0; index < dispatchThreads; index++) {
            try {
                deliveryExecutor.execute(dispatcher::dispatchNext);
            } catch (TaskRejectedException exception) {
                // All delivery workers are already busy. The durable outbox
                // remains pending and the next scheduler tick will retry.
                log.debug(
                        "[MEDIA-NOTIFY] Delivery pool saturated; pending events remain durable"
                );
                return;
            }
        }
    }
}
