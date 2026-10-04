package com.yatharth.contentplatform.source.anime.workflow;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeEpisodeWorkflowService {

    private final AnimeEpisodeWorkflowRepository workflowRepository;
    private final SourceContentRepository sourceContentRepository;
    private final AnimeEpisodeWorkflowProperties properties;
    private final ObjectMapper objectMapper;
    private final AnimeEpisodeWorkflowNotificationService notificationService;

    /**
     * Stage 1 only: audio preprocessing, mandatory full-episode transcript
     * verification, video preprocessing, then Episode Intelligence.
     * When all four are complete, the workflow becomes READY and waits for an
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
                && workflow.getTranscriptVerifiedAt() != null
                && workflow.getVideoCompletedAt() != null
                && workflow.getIntelligenceCompletedAt() != null) {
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

        // Resume exactly where Stage 1 stopped. Existing pre-V22 workflows
        // with completed audio/video preprocessing enter Episode Intelligence
        // instead of re-running either expensive local preprocessing stage.
        if (workflow.getAudioCompletedAt() == null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING);
        } else if (workflow.getTranscriptVerifiedAt() == null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.TRANSCRIPT_VERIFICATION);
        } else if (workflow.getVideoCompletedAt() == null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING);
        } else {
            workflow.setStage(AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE);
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
                || workflow.getTranscriptVerifiedAt() == null
                || workflow.getVideoCompletedAt() == null
                || workflow.getIntelligenceCompletedAt() == null) {
            throw new IllegalStateException(
                    "Creative production requires completed audio, full-episode transcript verification, video, and Episode Intelligence preprocessing"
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

    @Transactional(readOnly = true)
    public void assertWaitingForEpisodeIntelligence(Long sourceContentId) {
        AnimeEpisodeWorkflow workflow = workflowRepository
                .findBySourceContentId(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Anime episode workflow not found for source content: "
                                + sourceContentId
                ));

        if (workflow.getAudioCompletedAt() == null
                || workflow.getTranscriptVerifiedAt() == null
                || workflow.getVideoCompletedAt() == null) {
            throw new IllegalStateException(
                    "External Episode Intelligence requires completed audio, transcript verification, and video preprocessing"
            );
        }
        if (workflow.getIntelligenceCompletedAt() != null) {
            throw new IllegalStateException(
                    "Episode Intelligence is already complete for source content: "
                            + sourceContentId
            );
        }
        if (workflow.getStage() != AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE
                || workflow.getStatus() != AnimeEpisodeWorkflowStatus.WAITING_FOR_INTELLIGENCE) {
            throw new IllegalStateException(
                    "Episode workflow is not waiting for external intelligence. stage="
                            + workflow.getStage()
                            + ", status="
                            + workflow.getStatus()
            );
        }
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void markWaitingForTranscriptVerification(Long workflowId) {
        AnimeEpisodeWorkflow workflow = findRequired(workflowId);

        if (workflow.getStage() != AnimeEpisodeWorkflowStage.TRANSCRIPT_VERIFICATION) {
            throw new IllegalStateException(
                    "Only the transcript verification stage can wait for external verification"
            );
        }

        workflow.setStatus(
                AnimeEpisodeWorkflowStatus.WAITING_FOR_TRANSCRIPT_VERIFICATION
        );
        workflow.setNextAttemptAt(null);
        workflow.setWorkerId(null);
        workflow.setErrorMessage(null);
        workflowRepository.save(workflow);

        notifySafely(() -> notificationService.waitingForTranscriptVerification(
                workflow.getId(),
                workflow.getSourceContent().getId()
        ));
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void recordTranscriptVerificationReady(Long sourceContentId) {
        AnimeEpisodeWorkflow workflow = workflowRepository
                .findBySourceContentId(sourceContentId)
                .orElse(null);

        if (workflow == null) {
            return;
        }

        if (workflow.getAudioCompletedAt() == null) {
            throw new IllegalStateException(
                    "Transcript verification cannot complete before audio preprocessing"
            );
        }

        boolean wasTranscriptVerificationStage =
                workflow.getStage() == AnimeEpisodeWorkflowStage.TRANSCRIPT_VERIFICATION;

        if (workflow.getTranscriptVerifiedAt() == null) {
            workflow.setTranscriptVerifiedAt(Instant.now());
        }

        if (wasTranscriptVerificationStage) {
            if (workflow.getVideoCompletedAt() == null) {
                workflow.setStage(AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING);
                queueNow(workflow, true);
            } else if (workflow.getIntelligenceCompletedAt() == null) {
                workflow.setStage(AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE);
                queueNow(workflow, true);
            } else {
                workflow.setStage(AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED);
                workflow.setStatus(AnimeEpisodeWorkflowStatus.READY);
                workflow.setRetryCount(0);
                workflow.setNextAttemptAt(null);
                workflow.setWorkerId(null);
                workflow.setErrorMessage(null);
                workflow.setCompletedAt(null);
            }
        }

        workflowRepository.saveAndFlush(workflow);

        if (wasTranscriptVerificationStage) {
            notifySafely(() -> notificationService.stageCompleted(
                    workflow.getId(),
                    workflow.getSourceContent().getId(),
                    AnimeEpisodeWorkflowStage.TRANSCRIPT_VERIFICATION
            ));
        }
        if (workflow.getStatus() == AnimeEpisodeWorkflowStatus.READY
                && workflow.getStage()
                == AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED) {
            notifySafely(() -> notificationService.preprocessingReady(
                    workflow.getId(),
                    workflow.getSourceContent().getId()
            ));
        }
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void markWaitingForEpisodeIntelligence(Long workflowId) {
        AnimeEpisodeWorkflow workflow = findRequired(workflowId);

        if (workflow.getStage() != AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE) {
            throw new IllegalStateException(
                    "Only the Episode Intelligence stage can wait for external intelligence"
            );
        }

        workflow.setStatus(AnimeEpisodeWorkflowStatus.WAITING_FOR_INTELLIGENCE);
        workflow.setNextAttemptAt(null);
        workflow.setWorkerId(null);
        workflow.setErrorMessage(null);
        workflowRepository.save(workflow);

        notifySafely(() -> notificationService.waitingForEpisodeIntelligence(
                workflow.getId(),
                workflow.getSourceContent().getId()
        ));
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public AnimeEpisodeWorkflowResponse completeExternalEpisodeIntelligence(
            Long sourceContentId
    ) {
        AnimeEpisodeWorkflow workflow = workflowRepository
                .findBySourceContentId(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Anime episode workflow not found for source content: "
                                + sourceContentId
                ));

        if (workflow.getStage() != AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE
                || workflow.getStatus() != AnimeEpisodeWorkflowStatus.WAITING_FOR_INTELLIGENCE) {
            throw new IllegalStateException(
                    "Episode workflow is not waiting for external intelligence"
            );
        }
        if (workflow.getAudioCompletedAt() == null
                || workflow.getTranscriptVerifiedAt() == null
                || workflow.getVideoCompletedAt() == null) {
            throw new IllegalStateException(
                    "External Episode Intelligence requires completed audio, transcript verification, and video preprocessing"
            );
        }

        workflow.setIntelligenceCompletedAt(Instant.now());
        workflow.setStage(AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.READY);
        workflow.setRetryCount(0);
        workflow.setNextAttemptAt(null);
        workflow.setWorkerId(null);
        workflow.setErrorMessage(null);
        workflow.setCompletedAt(null);

        AnimeEpisodeWorkflow saved = workflowRepository.saveAndFlush(workflow);

        notifySafely(() -> notificationService.stageCompleted(
                saved.getId(),
                saved.getSourceContent().getId(),
                AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE
        ));
        notifySafely(() -> notificationService.preprocessingReady(
                saved.getId(),
                saved.getSourceContent().getId()
        ));

        return AnimeEpisodeWorkflowResponse.from(saved);
    }

    @Transactional
    public int recoverInterruptedProcessing() {
        List<AnimeEpisodeWorkflow> interrupted = workflowRepository
                .findAllByStatus(AnimeEpisodeWorkflowStatus.PROCESSING);

        for (AnimeEpisodeWorkflow workflow : interrupted) {
            workflow.setStatus(AnimeEpisodeWorkflowStatus.QUEUED);
            workflow.setWorkerId(null);
            workflow.setNextAttemptAt(null);
            workflow.setCompletedAt(null);
            workflow.setErrorMessage(
                    "Recovered interrupted workflow after application restart"
            );
        }

        if (!interrupted.isEmpty()) {
            workflowRepository.saveAll(interrupted);
            workflowRepository.flush();

            for (AnimeEpisodeWorkflow workflow : interrupted) {
                if (isPreprocessingNotificationStage(workflow.getStage())) {
                    notifySafely(() -> notificationService.recoveredAfterRestart(
                            workflow.getId(),
                            workflow.getSourceContent().getId(),
                            workflow.getStage()
                    ));
                }
            }
        }

        return interrupted.size();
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

        AnimeEpisodeWorkflow saved = workflowRepository.saveAndFlush(workflow);

        if (isPreprocessingNotificationStage(saved.getStage())) {
            notifySafely(() -> notificationService.stageStarted(
                    saved.getId(),
                    saved.getSourceContent().getId(),
                    saved.getStage()
            ));
        }

        return saved;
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
            case TRANSCRIPT_VERIFICATION -> workflow.setTranscriptVerifiedAt(now);
            case VIDEO_PREPROCESSING -> workflow.setVideoCompletedAt(now);
            case EPISODE_INTELLIGENCE -> workflow.setIntelligenceCompletedAt(now);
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

        if (isPreprocessingNotificationStage(completedStage)) {
            notifySafely(() -> notificationService.stageCompleted(
                    workflow.getId(),
                    workflow.getSourceContent().getId(),
                    completedStage
            ));
        }
        if (nextStage == AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED) {
            notifySafely(() -> notificationService.preprocessingReady(
                    workflow.getId(),
                    workflow.getSourceContent().getId()
            ));
        }
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void saveGeminiAsset(
            Long workflowId,
            String sourceFingerprint,
            String fileName,
            String videoUri,
            String mimeType,
            Instant expiresAt
    ) {
        AnimeEpisodeWorkflow workflow = findRequired(workflowId);

        if (sourceFingerprint == null || sourceFingerprint.isBlank()
                || fileName == null || fileName.isBlank()
                || videoUri == null || videoUri.isBlank()
                || mimeType == null || mimeType.isBlank()) {
            throw new IllegalArgumentException(
                    "Gemini episode asset metadata is incomplete"
            );
        }

        workflow.setGeminiSourceFingerprint(sourceFingerprint);
        workflow.setGeminiFileName(fileName);
        workflow.setGeminiVideoUri(videoUri);
        workflow.setGeminiMimeType(mimeType);
        workflow.setGeminiAssetUploadedAt(Instant.now());
        workflow.setGeminiFileExpiresAt(expiresAt);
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

            if (isPreprocessingNotificationStage(workflow.getStage())) {
                notifySafely(() -> notificationService.stageFailed(
                        workflow.getId(),
                        workflow.getSourceContent().getId(),
                        workflow.getStage(),
                        errorMessage
                ));
            }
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

        if (isPreprocessingNotificationStage(workflow.getStage())) {
            notifySafely(() -> notificationService.retryScheduled(
                    workflow.getId(),
                    workflow.getSourceContent().getId(),
                    workflow.getStage(),
                    nextRetry,
                    errorMessage
            ));
        }
    }

    private boolean isPreprocessingNotificationStage(
            AnimeEpisodeWorkflowStage stage
    ) {
        return stage == AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING
                || stage == AnimeEpisodeWorkflowStage.TRANSCRIPT_VERIFICATION
                || stage == AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING
                || stage == AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE;
    }

    private void notifySafely(Runnable notification) {
        try {
            notification.run();
        } catch (RuntimeException exception) {
            log.warn(
                    "[ANIME-WORKFLOW] Notification enqueue failed without blocking workflow progress: {}",
                    exception.getMessage()
            );
        }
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


