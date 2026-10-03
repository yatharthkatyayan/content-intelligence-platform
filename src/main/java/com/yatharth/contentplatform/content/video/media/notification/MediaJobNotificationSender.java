package com.yatharth.contentplatform.content.video.media.notification;

public interface MediaJobNotificationSender {

    String provider();

    void send(MediaJobNotificationEvent event);
}
