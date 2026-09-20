package com.yatharth.contentplatform.content.idea;

import com.yatharth.contentplatform.content.pipeline.ContentProductionPipeline;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;

@Component
@RequiredArgsConstructor
@Slf4j
public class ContentIdeaProductionListener {

    private final ContentProductionPipeline contentProductionPipeline;

    @Async("contentProcessingExecutor")
    @TransactionalEventListener
    public void handleContentIdeaSelected(
            ContentIdeaSelectedEvent event
    ) {

        log.info(
                "Starting automatic content production. ideaId={}",
                event.ideaId()
        );

        try {

            contentProductionPipeline.process(
                    event.ideaId()
            );

            log.info(
                    "Automatic content production pipeline handed off to media queue. ideaId={}",
                    event.ideaId()
            );

        } catch (Exception exception) {

            log.error(
                    "Automatic content production failed. ideaId={}",
                    event.ideaId(),
                    exception
            );
        }
    }
}