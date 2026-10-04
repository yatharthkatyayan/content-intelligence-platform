package com.yatharth.contentplatform.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.concurrent.ThreadPoolTaskScheduler;

@Configuration
public class ProcessingSchedulingConfig {

    @Bean(name = "animeWorkflowTaskScheduler")
    public ThreadPoolTaskScheduler animeWorkflowTaskScheduler() {
        return singleThreadScheduler("anime-workflow-");
    }

    @Bean(name = "mediaProcessingTaskScheduler")
    public ThreadPoolTaskScheduler mediaProcessingTaskScheduler() {
        return singleThreadScheduler("media-processing-");
    }

    @Bean(name = "analyticsTaskScheduler")
    public ThreadPoolTaskScheduler analyticsTaskScheduler() {
        return singleThreadScheduler("analytics-sync-");
    }

    private ThreadPoolTaskScheduler singleThreadScheduler(
            String threadNamePrefix
    ) {
        ThreadPoolTaskScheduler scheduler = new ThreadPoolTaskScheduler();
        scheduler.setPoolSize(1);
        scheduler.setThreadNamePrefix(threadNamePrefix);
        scheduler.setRemoveOnCancelPolicy(true);
        scheduler.setWaitForTasksToCompleteOnShutdown(false);
        scheduler.initialize();
        return scheduler;
    }
}
