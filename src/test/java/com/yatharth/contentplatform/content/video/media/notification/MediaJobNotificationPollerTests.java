package com.yatharth.contentplatform.content.video.media.notification;

import org.junit.jupiter.api.Test;
import org.springframework.core.task.SyncTaskExecutor;

import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;

class MediaJobNotificationPollerTests {

    @Test
    void oneDeliveryWorkerIsAllowedForSingleTelegramChat() {
        MediaJobNotificationDispatcher dispatcher =
                mock(MediaJobNotificationDispatcher.class);

        MediaJobNotificationPoller poller =
                new MediaJobNotificationPoller(
                        dispatcher,
                        new SyncTaskExecutor(),
                        1
                );

        poller.dispatchAvailable();

        verify(dispatcher, times(1)).dispatchNext();
    }

    @Test
    void onePollFansOutAcrossConfiguredDeliveryWorkers() {
        MediaJobNotificationDispatcher dispatcher =
                mock(MediaJobNotificationDispatcher.class);

        MediaJobNotificationPoller poller =
                new MediaJobNotificationPoller(
                        dispatcher,
                        new SyncTaskExecutor(),
                        4
                );

        poller.dispatchAvailable();

        verify(dispatcher, times(4)).dispatchNext();
    }
}
