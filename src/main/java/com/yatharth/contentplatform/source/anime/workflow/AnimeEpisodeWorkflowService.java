package com.yatharth.contentplatform.source.anime.workflow;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.List;

@Service
@RequiredArgsConstructor
public class AnimeEpisodeWorkflowService {

    private final AnimeEpisodeWorkflowRepository workflowRepository;
    private final SourceContentRepository sourceContentRepository;
    private final AnimeEpisodeWorkflowProperties properties;
    private final ObjectMapper objectMapper;

    /**
     * Stage 1 only: audio preprocessing followed by video preprocessing.
     * When both are complete, the workflow becomes READY and waits for an
     * explicit creative-stage start from the operator.
     */
    @Transactional
    public AnimeEpisodeWorkflowResponse startPreprocessing(Long sourceContentId) {
        SourceContent sourceContent = requiredSource(sourceContentId);
        validateLocalAnimeSource(sourceContent);

        AnimeEpisodeWorkflow workflow = workflowRepository
                .findBySourceContentId(sourceContentId)
                .orElse(null);

        if (workflow == null) {
            workflow = new AnimeEpisodeWorkflow();
            workflow.setSourceContent(sourceContent);
            workflow.setStatus(AnimeEpisodeWorkflowStatus.QUEUED);
            workflow.setStage(AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING);
            workflow.setRetryCount(0);
            return AnimeEpisodeWorkflowResponse.from(
                    workflowRepository.saveAndFlush(workflow)
            );
        }

        // Preprocessing is already complete. Normalize the workflow to the
        // explicit hand-off point instead of re-running expensive work.
        if (workflow.getAudioCompletedAt() != null
                && workflow.getVideoCompletedAt() != null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED);
            workflow.setStatus(AnimeEpisodeWorkflowStatus.READY);
            workflow.setRetryCount(0);
            workflow.setNextAttemptAt(null);
            workflow.setWorkerId(null);
            workflow.setErrorMessage(null);
            workflow.setCompletedAt(null);
            return AnimeEpisodeWorkflowResponse.from(
                    workflowRepository.saveAndFlush(workflow)
            );
        }

        // Resume exactly where Stage 1 stopped. Do not reset successful audio.
        if (workflow.getAudioCompletedAt() != null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING);
        } else {
            workflow.setStage(AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING);
        }

        queueNow(workflow, true);
        return AnimeEpisodeWorkflowResponse.from(
                workflowRepository.saveAndFlush(workflow)
        );
    }

    /**
     * Stage 2 only: candidate discovery/planning and creative rendering.
     */
    @Transactional
    public AnimeEpisodeWorkflowResponse startCreative(Long sourceContentId) {
        SourceContent sourceContent = requiredSource(sourceContentId);
        validateLocalAnimeSource(sourceContent);

        AnimeEpisodeWorkflow workflow = workflowRepository
                .findBySourceContentId(sourceContentId)
                .orElseThrow(() -> new IllegalStateException(
                        "Anime episode must be preprocessed before creative production"
                ));

        if (workflow.getAudioCompletedAt() == null
                || workflow.getVideoCompletedAt() == null) {
            throw new IllegalStateException(
                    "Creative production requires completed audio and video preprocessing"
            );
        }

        if (workflow.getStatus() == AnimeEpisodeWorkflowStatus.COMPLETED
                || workflow.getStatus() == AnimeEpisodeWorkflowStatus.COMPLETED_WITH_FAILURES) {
            return AnimeEpisodeWorkflowResponse.from(workflow);
        }

        // Every explicit creative start first reconciles the persisted candidate
        // plans/jobs. This is cheap for healthy existing jobs, but it is important
        // for FAILED/errored render requests because those must be freshly replanned
        // instead of blindly resubmitting the same invalid payload.
        workflow.setStage(AnimeEpisodeWorkflowStage.MOMENT_HOOK_PLANNING);

        queueNow(workflow, true);
        return AnimeEpisodeWorkflowResponse.from(
                workflowRepository.saveAndFlush(workflow)
        );
    }

    /**
     * Pause automatic retry/polling. An already-running external operation is
     * not forcibly killed; when it returns, advance/failure handling preserves
     * PAUSED rather than scheduling another task.
     */
    @Transactional
    public AnimeEpisodeWorkflowResponse pause(Long sourceContentId) {
        AnimeEpisodeWorkflow workflow = workflowRepository
                .findBySourceContentId(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Anime episode workflow not found for source content: "
                                + sourceContentId
                ));

        if (workflow.getStatus() == AnimeEpisodeWorkflowStatus.COMPLETED
                || workflow.getStatus() == AnimeEpisodeWorkflowStatus.COMPLETED_WITH_FAILURES) {
            return AnimeEpisodeWorkflowResponse.from(workflow);
        }

        workflow.setStatus(AnimeEpisodeWorkflowStatus.PAUSED);
        workflow.setNextAttemptAt(null);
        workflow.setWorkerId(null);

        return AnimeEpisodeWorkflowResponse.from(
                workflowRepository.saveAndFlush(workflow)
        );
    }

    @Transactional(readOnly = true)
    public boolean isPaused(Long workflowId) {
        return findRequired(workflowId).getStatus() == AnimeEpisodeWorkflowStatus.PAUSED;
    }

    @Transactional(readOnly = true)
    public AnimeEpisodeWorkflowResponse get(Long sourceContentId) {
        AnimeEpisodeWorkflow workflow = workflowRepository
                .findBySourceContentId(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Anime episode workflow not found for source content: "
                                + sourceContentId
                ));

        return AnimeEpisodeWorkflowResponse.from(workflow);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public AnimeEpisodeWorkflow claimNext(String workerId) {
        AnimeEpisodeWorkflow workflow = workflowRepository
                .findNextQueuedForUpdate()
                .orElse(null);

        if (workflow == null) {
            return null;
        }

        workflow.setStatus(AnimeEpisodeWorkflowStatus.PROCESSING);
        workflow.setWorkerId(workerId);
        workflow.setNextAttemptAt(null);
        workflow.setErrorMessage(null);

        if (workflow.getStartedAt() == null) {
            workflow.setStartedAt(Instant.now());
        }

        return workflowRepository.saveAndFlush(workflow);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void advance(
            Long workflowId,
            AnimeEpisodeWorkflowStage completedStage,
            AnimeEpisodeWorkflowStage nextStage
    ) {
        AnimeEpisodeWorkflow workflow = findRequired(workflowId);
        Instant now = Instant.now();

        if (workflow.getStage() != completedStage) {
            throw new IllegalStateException(
                    "Anime episode workflow stage changed while processing. expected="
                            + completedStage + ", actual=" + workflow.getStage()
            );
        }

        switch (completedStage) {
            case AUDIO_PREPROCESSING -> workflow.setAudioCompletedAt(now);
            case VIDEO_PREPROCESSING -> workflow.setVideoCompletedAt(now);
            case MOMENT_HOOK_PLANNING -> workflow.setPlanningCompletedAt(now);
            default -> {
            }
        }

        workflow.setStage(nextStage);
        workflow.setRetryCount(0);
        workflow.setNextAttemptAt(null);
        workflow.setWorkerId(null);
        workflow.setErrorMessage(null);

        if (nextStage == AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED) {
            workflow.setStatus(AnimeEpisodeWorkflowStatus.READY);
        } else if (workflow.getStatus() == AnimeEpisodeWorkflowStatus.PAUSED) {
            workflow.setStatus(AnimeEpisodeWorkflowStatus.PAUSED);
        } else {
            workflow.setStatus(AnimeEpisodeWorkflowStatus.QUEUED);
        }

        workflowRepository.save(workflow);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void deferMediaPolling(
            Long workflowId,
            long delaySeconds
    ) {
        AnimeEpisodeWorkflow workflow = findRequired(workflowId);

        if (workflow.getStatus() == AnimeEpisodeWorkflowStatus.PAUSED) {
            workflow.setNextAttemptAt(null);
            workflow.setWorkerId(null);
            workflowRepository.save(workflow);
            return;
        }

        workflow.setStatus(AnimeEpisodeWorkflowStatus.QUEUED);
        workflow.setWorkerId(null);
        workflow.setErrorMessage(null);
        workflow.setNextAttemptAt(
                Instant.now().plusSeconds(Math.max(1L, delaySeconds))
        );
        workflowRepository.save(workflow);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void saveDiscoveredCandidates(
            Long workflowId,
            List<CandidateMoment> candidates
    ) {
        if (candidates == null || candidates.isEmpty()) {
            throw new IllegalArgumentException(
                    "Discovered anime candidates cannot be empty"
            );
        }

        AnimeEpisodeWorkflow workflow = findRequired(workflowId);

        try {
            workflow.setDiscoveredCandidatesJson(
                    objectMapper.writeValueAsString(candidates)
            );
            workflow.setDiscoveredCandidateCount(candidates.size());
            workflowRepository.save(workflow);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to persist discovered anime candidates",
                    exception
            );
        }
    }

    public List<CandidateMoment> loadDiscoveredCandidates(
            AnimeEpisodeWorkflow workflow
    ) {
        if (workflow == null
                || workflow.getDiscoveredCandidatesJson() == null
                || workflow.getDiscoveredCandidatesJson().isBlank()) {
            return List.of();
        }

        try {
            return objectMapper.readValue(
                    workflow.getDiscoveredCandidatesJson(),
                    new TypeReference<List<CandidateMoment>>() {
                    }
            );
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to deserialize persisted anime candidates",
                    exception
            );
        }
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void complete(
            Long workflowId,
            boolean hasMediaFailures
    ) {
        AnimeEpisodeWorkflow workflow = findRequired(workflowId);
        workflow.setStage(AnimeEpisodeWorkflowStage.COMPLETED);
        workflow.setStatus(
                hasMediaFailures
                        ? AnimeEpisodeWorkflowStatus.COMPLETED_WITH_FAILURES
                        : AnimeEpisodeWorkflowStatus.COMPLETED
        );
        workflow.setCompletedAt(Instant.now());
        workflow.setNextAttemptAt(null);
        workflow.setWorkerId(null);
        workflow.setErrorMessage(null);
        workflowRepository.save(workflow);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void handleFailure(
            Long workflowId,
            String errorMessage,
            boolean indefinitelyRetryable
    ) {
        AnimeEpisodeWorkflow workflow = findRequired(workflowId);

        // The user explicitly paused the pipeline while an operation was in flight.
        // Persist the error for visibility but do not schedule another attempt.
        if (workflow.getStatus() == AnimeEpisodeWorkflowStatus.PAUSED) {
            workflow.setNextAttemptAt(null);
            workflow.setWorkerId(null);
            workflow.setErrorMessage(errorMessage);
            workflowRepository.save(workflow);
            return;
        }

        int currentRetry = workflow.getRetryCount() == null
                ? 0
                : workflow.getRetryCount();
        int nextRetry = currentRetry + 1;

        if (!indefinitelyRetryable
                && nextRetry > properties.maxRetries()) {
            workflow.setStatus(AnimeEpisodeWorkflowStatus.FAILED);
            workflow.setRetryCount(currentRetry);
            workflow.setNextAttemptAt(null);
            workflow.setWorkerId(null);
            workflow.setErrorMessage(errorMessage);
            workflow.setCompletedAt(Instant.now());
            workflowRepository.save(workflow);
            return;
        }

        long exponent = Math.min(Math.max(0, nextRetry - 1), 20);
        long delay = properties.baseDelaySeconds() * (1L << exponent);
        delay = Math.min(delay, properties.maxDelaySeconds());

        workflow.setStatus(AnimeEpisodeWorkflowStatus.QUEUED);
        workflow.setRetryCount(nextRetry);
        workflow.setNextAttemptAt(Instant.now().plusSeconds(Math.max(1L, delay)));
        workflow.setWorkerId(null);
        workflow.setErrorMessage(errorMessage);
        workflow.setCompletedAt(null);
        workflowRepository.save(workflow);
    }

    private void queueNow(
            AnimeEpisodeWorkflow workflow,
            boolean clearCompletedAt
    ) {
        workflow.setStatus(AnimeEpisodeWorkflowStatus.QUEUED);
        workflow.setRetryCount(0);
        workflow.setNextAttemptAt(null);
        workflow.setWorkerId(null);
        workflow.setErrorMessage(null);
        if (clearCompletedAt) {
            workflow.setCompletedAt(null);
        }
    }

    private SourceContent requiredSource(Long sourceContentId) {
        return sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found with id: " + sourceContentId
                ));
    }

    private AnimeEpisodeWorkflow findRequired(Long workflowId) {
        return workflowRepository.findById(workflowId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Anime episode workflow not found: " + workflowId
                ));
    }

    private void validateLocalAnimeSource(SourceContent sourceContent) {
        if (sourceContent.getUrl() == null
                || !sourceContent.getUrl().startsWith("local-media:///")) {
            throw new IllegalArgumentException(
                    "Anime episode processing currently requires local-media source content"
            );
        }
    }
}
