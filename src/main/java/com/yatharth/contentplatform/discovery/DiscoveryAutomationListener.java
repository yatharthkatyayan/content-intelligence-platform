package com.yatharth.contentplatform.discovery;

import com.yatharth.contentplatform.content.entity.CandidateStatus;
import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.service.AutomaticIdeaSelectionService;
import com.yatharth.contentplatform.content.idea.service.ContentIdeaService;
import com.yatharth.contentplatform.content.service.ContentCandidateService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;

import java.util.List;

@Component
@RequiredArgsConstructor
@Slf4j
public class DiscoveryAutomationListener {

    private final ContentCandidateService contentCandidateService;
    private final ContentIdeaService contentIdeaService;
    private final AutomaticIdeaSelectionService automaticIdeaSelectionService;

    @Async("contentProcessingExecutor")
    @TransactionalEventListener
    public void handleSourceContentDiscovered(
            SourceContentDiscoveredEvent event
    ) {

        log.info(
                "Processing discovered source content asynchronously. " +
                        "sourceContentId={}, niche={}",
                event.sourceContentId(),
                event.niche()
        );

        try {

            ContentCandidate candidate =
                    contentCandidateService.analyze(
                            event.sourceContentId(),
                            event.niche()
                    );

            log.info(
                    "Candidate analysis completed. " +
                            "sourceContentId={}, candidateId={}, " +
                            "status={}, opportunityScore={}",
                    event.sourceContentId(),
                    candidate.getId(),
                    candidate.getStatus(),
                    candidate.getOpportunityScore()
            );

            if (candidate.getStatus() != CandidateStatus.SHORTLISTED) {

                log.info(
                        "Candidate not shortlisted. " +
                                "Skipping idea generation. candidateId={}",
                        candidate.getId()
                );

                return;
            }

            List<ContentIdea> ideas =
                    contentIdeaService.generateIdeas(
                            candidate.getId(),
                            event.niche()
                    );

            log.info(
                    "AI idea generation completed. " +
                            "candidateId={}, ideasGenerated={}",
                    candidate.getId(),
                    ideas.size()
            );

            if (ideas.isEmpty()) {

                log.warn(
                        "No ideas generated for shortlisted candidate. " +
                                "candidateId={}",
                        candidate.getId()
                );

                return;
            }

            ContentIdea selectedIdea =
                    automaticIdeaSelectionService.selectBestIdea(
                            candidate.getId()
                    );

            log.info(
                    "Best idea automatically selected. " +
                            "candidateId={}, ideaId={}, title={}",
                    candidate.getId(),
                    selectedIdea.getId(),
                    selectedIdea.getTitle()
            );

        } catch (Exception exception) {

            log.error(
                    "Automatic content processing failed. " +
                            "sourceContentId={}",
                    event.sourceContentId(),
                    exception
            );
        }
    }
}