package com.yatharth.contentplatform.source.anime.workflow;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;

@Component
@RequiredArgsConstructor
@Slf4j
public class AnimeEpisodeWorkflowRecovery {

    private final AnimeEpisodeWorkflowService workflowService;

    @EventListener(ApplicationReadyEvent.class)
    public void recoverInterruptedWorkflows() {
        int recovered = workflowService.recoverInterruptedProcessing();
        if (recovered > 0) {
            log.warn(
                    "[ANIME-WORKFLOW] Requeued {} interrupted workflow(s) after application restart",
                    recovered
            );
        }
    }
}
