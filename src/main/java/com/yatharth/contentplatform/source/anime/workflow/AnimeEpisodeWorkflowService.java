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
     * Stage 1 only: analysis proxy, audio preprocessing, video preprocessing,
     * mandatory full-episode caption validation, then Episode Intelligence.
     * When all five are complete, the workflow becomes READY and waits for an
     * explicit creative-stage start from the operator.
     */
    @Transactional
    public AnimeEpisodeWorkflowResponse startPreprocessing(Long sourceContentId) {
        return startPreprocessingInternal(sourceContentId, true);
    }

    @Transactional
    public List<AnimeEpisodeWorkflowResponse> startPreprocessingBatch(
            List<Long> sourceContentIds
    ) {
        if (sourceContentIds == null || sourceContentIds.isEmpty()) {
            throw new IllegalArgumentException(
                    "sourceContentIds are required for batch preprocessing"
            );
        }

        List<Long> ids = sourceContentIds.stream()
                .peek(id -> {
                    if (id == null || id <= 0) {
                        throw new IllegalArgumentException(
                                "sourceContentIds must contain only positive IDs"
                        );
                    }
                })
                .distinct()
                .toList();

        if (ids.size() > 100) {
            throw new IllegalArgumentException(
                    "Batch preprocessing supports at most 100 episodes"
            );
        }

        List<AnimeEpisodeWorkflowResponse> responses = ids.stream()
                .map(id -> startPreprocessingInternal(id, false))
                .toList();

        long queuedCount = responses.stream()
                .filter(response ->
                        response.status() == AnimeEpisodeWorkflowStatus.QUEUED
                                || response.status() == AnimeEpisodeWorkflowStatus.PROCESSING
                )
                .count();

        notifySafely(() -> notificationService.batchQueued(
                ids,
                queuedCount
        ));

        return responses;
    }

    private AnimeEpisodeWorkflowResponse startPreprocessingInternal(
            Long sourceContentId,
            boolean notifyQueued
    ) {
        SourceContent sourceContent = requiredSource(sourceContentId);
        validateLocalAnimeSource(sourceContent);

        AnimeEpisodeWorkflow workflow = workflowRepository
                .findBySourceContentId(sourceContentId)
                .orElse(null);

        if (workflow != null
                && workflow.getStatus() == AnimeEpisodeWorkflowStatus.PROCESSING) {
            // Idempotency/safety: never rewrite the stage or lease of a workflow
            // that has already been claimed. A batch queue request may race the
            // serialized processor while a long proxy/WhisperX/video call is in
            // flight; returning the live state avoids corrupting that execution.
            return AnimeEpisodeWorkflowResponse.from(workflow);
        }

        if (workflow == null) {
            workflow = new AnimeEpisodeWorkflow();
            workflow.setSourceContent(sourceContent);
            workflow.setStatus(AnimeEpisodeWorkflowStatus.QUEUED);
            workflow.setStage(AnimeEpisodeWorkflowStage.ANALYSIS_PROXY);
            workflow.setRetryCount(0);
            AnimeEpisodeWorkflow saved = workflowRepository.saveAndFlush(workflow);
            if (notifyQueued) {
                notifySafely(() -> notificationService.queued(
                        saved.getId(),
                        saved.getSourceContent().getId()
                ));
            }
            return AnimeEpisodeWorkflowResponse.from(saved);
        }

        // Preprocessing is already complete. Normalize the workflow to the
        // explicit hand-off point instead of re-running expensive work.
        if (workflow.getAnalysisProxyCompletedAt() != null
                && workflow.getAudioCompletedAt() != null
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

        // Resume exactly where Stage 1 stopped. Proxy creation is always the
        // first durable prerequisite so later caption validation can use the
        // lightweight artifact instead of reopening the full episode.
        if (workflow.getAnalysisProxyCompletedAt() == null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.ANALYSIS_PROXY);
        } else if (workflow.getAudioCompletedAt() == null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING);
        } else if (workflow.getVideoCompletedAt() == null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING);
        } else if (workflow.getTranscriptVerifiedAt() == null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.CAPTION_VALIDATION);
        } else {
            workflow.setStage(AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE);
        }

        queueNow(workflow, true);
        AnimeEpisodeWorkflow saved = workflowRepository.saveAndFlush(workflow);
        if (notifyQueued) {
            notifySafely(() -> notificationService.queued(
                    saved.getId(),
                    saved.getSourceContent().getId()
            ));
        }
        return AnimeEpisodeWorkflowResponse.from(saved);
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

        // Grandfather legacy workflows that completed the pre-proxy contract.
        // New or explicitly re-preprocessed episodes persist ANALYSIS_PROXY first,
        // but already-completed expensive work is not invalidated solely because
        // proxy metadata was introduced later.
        if (workflow.getAudioCompletedAt() == null
                || workflow.getTranscriptVerifiedAt() == null
                || workflow.getVideoCompletedAt() == null
                || workflow.getIntelligenceCompletedAt() == null) {
            throw new IllegalStateException(
                    "Creative production requires completed audio, full-episode caption validation, video, and Episode Intelligence preprocessing"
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

        if (workflow.getAnalysisProxyCompletedAt() == null
                || workflow.getAudioCompletedAt() == null
                || workflow.getTranscriptVerifiedAt() == null
                || workflow.getVideoCompletedAt() == null) {
            throw new IllegalStateException(
                    "External Episode Intelligence requires completed analysis proxy, audio, caption validation, and video preprocessing"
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
    public void markWaitingForCaptionValidation(Long workflowId) {
        AnimeEpisodeWorkflow workflow = findRequired(workflowId);

        if (workflow.getStage() != AnimeEpisodeWorkflowStage.CAPTION_VALIDATION) {
            throw new IllegalStateException(
                    "Only the caption validation stage can wait for external correction"
            );
        }

        workflow.setStatus(
                AnimeEpisodeWorkflowStatus.WAITING_FOR_CAPTION_VALIDATION
        );
        workflow.setNextAttemptAt(null);
        workflow.setWorkerId(null);
        workflow.setErrorMessage(null);
        workflowRepository.save(workflow);

        notifySafely(() -> notificationService.captionValidationRequired(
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

        if (workflow.getAnalysisProxyCompletedAt() == null
                || workflow.getAudioCompletedAt() == null
                || workflow.getVideoCompletedAt() == null) {
            throw new IllegalStateException(
                    "Caption validation cannot complete before analysis proxy, audio, and video preprocessing"
            );
        }

        boolean wasCaptionValidationStage =
                workflow.getStage() == AnimeEpisodeWorkflowStage.CAPTION_VALIDATION;

        if (workflow.getTranscriptVerifiedAt() == null) {
            workflow.setTranscriptVerifiedAt(Instant.now());
        }

        if (wasCaptionValidationStage) {
            if (workflow.getIntelligenceCompletedAt() == null) {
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
        if (workflow.getAnalysisProxyCompletedAt() == null
                || workflow.getAudioCompletedAt() == null
                || workflow.getTranscriptVerifiedAt() == null
                || workflow.getVideoCompletedAt() == null) {
            throw new IllegalStateException(
                    "External Episode Intelligence requires completed analysis proxy, audio, caption validation, and video preprocessing"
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
                if (isPreprocessingStage(workflow.getStage())) {
                    notifySafely(() -> notificationService.queued(
                            workflow.getId(),
                            workflow.getSourceContent().getId()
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

        boolean firstProcessingStart = workflow.getStartedAt() == null;
        if (firstProcessingStart) {
            workflow.setStartedAt(Instant.now());
        }

        AnimeEpisodeWorkflow saved = workflowRepository.saveAndFlush(workflow);

        if (firstProcessingStart && isPreprocessingStage(saved.getStage())) {
            notifySafely(() -> notificationService.processingStarted(
                    saved.getId(),
                    saved.getSourceContent().getId()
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
            case ANALYSIS_PROXY -> workflow.setAnalysisProxyCompletedAt(now);
            case AUDIO_PREPROCESSING -> workflow.setAudioCompletedAt(now);
            case CAPTION_VALIDATION -> workflow.setTranscriptVerifiedAt(now);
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

        if (nextStage == AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED) {
            notifySafely(() -> notificationService.preprocessingReady(
                    workflow.getId(),
                    workflow.getSourceContent().getId()
            ));
        }
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void completeAnalysisProxy(
            Long workflowId,
            String sourceFingerprint,
            String proxyConfigFingerprint,
            String proxyFileName,
            double durationSeconds
    ) {
        AnimeEpisodeWorkflow workflow = findRequired(workflowId);

        if (workflow.getStage() != AnimeEpisodeWorkflowStage.ANALYSIS_PROXY) {
            throw new IllegalStateException(
                    "Analysis proxy completion requires ANALYSIS_PROXY stage"
            );
        }
        if (sourceFingerprint == null || sourceFingerprint.isBlank()
                || proxyConfigFingerprint == null
                || proxyConfigFingerprint.isBlank()
                || proxyFileName == null
                || proxyFileName.isBlank()
                || !Double.isFinite(durationSeconds)
                || durationSeconds <= 0.0) {
            throw new IllegalArgumentException(
                    "Complete analysis proxy metadata is required"
            );
        }

        workflow.setAnalysisProxySourceFingerprint(sourceFingerprint);
        workflow.setAnalysisProxyConfigFingerprint(proxyConfigFingerprint);
        workflow.setAnalysisProxyFileName(proxyFileName);
        workflow.setAnalysisProxyDurationSeconds(durationSeconds);
        workflow.setAnalysisProxyCompletedAt(Instant.now());
        workflow.setRetryCount(0);
        workflow.setNextAttemptAt(null);
        workflow.setWorkerId(null);
        workflow.setErrorMessage(null);

        if (workflow.getAudioCompletedAt() == null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING);
        } else if (workflow.getVideoCompletedAt() == null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING);
        } else if (workflow.getTranscriptVerifiedAt() == null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.CAPTION_VALIDATION);
        } else if (workflow.getIntelligenceCompletedAt() == null) {
            workflow.setStage(AnimeEpisodeWorkflowStage.EPISODE_INTELLIGENCE);
        } else {
            workflow.setStage(AnimeEpisodeWorkflowStage.PREPROCESSING_COMPLETED);
            workflow.setStatus(AnimeEpisodeWorkflowStatus.READY);
            workflow.setCompletedAt(null);
            workflowRepository.save(workflow);
            notifySafely(() -> notificationService.preprocessingReady(
                    workflow.getId(),
                    workflow.getSourceContent().getId()
            ));
            return;
        }

        if (workflow.getStatus() == AnimeEpisodeWorkflowStatus.PAUSED) {
            workflow.setStatus(AnimeEpisodeWorkflowStatus.PAUSED);
        } else {
            workflow.setStatus(AnimeEpisodeWorkflowStatus.QUEUED);
        }

        workflowRepository.save(workflow);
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

            if (isPreprocessingStage(workflow.getStage())) {
                notifySafely(() -> notificationService.preprocessingFailed(
                        workflow.getId(),
                        workflow.getSourceContent().getId(),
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

    }

    private boolean isPreprocessingStage(
            AnimeEpisodeWorkflowStage stage
    ) {
        return stage == AnimeEpisodeWorkflowStage.ANALYSIS_PROXY
                || stage == AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING
                || stage == AnimeEpisodeWorkflowStage.VIDEO_PREPROCESSING
                || stage == AnimeEpisodeWorkflowStage.CAPTION_VALIDATION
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


