package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.ai.AiRateLimitException;
import com.yatharth.contentplatform.ai.AiTransientException;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobService;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HexFormat;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeMomentHookBatchProductionService {

    private final AnimeMomentHookPipelineService pipelineService;
    private final MediaProcessingJobService mediaProcessingJobService;

    public List<MediaProcessingJobResponse> jobsForSource(
            Long sourceContentId
    ) {
        return mediaProcessingJobService
                .findCreativeJobsForSource(sourceContentId)
                .stream()
                .map(MediaProcessingJobResponse::from)
                .toList();
    }

    public AnimeMomentHookBatchQueueResponse queueAllCandidates(
            Long sourceContentId
    ) {
        return queueCandidateDefinitions(
                sourceContentId,
                pipelineService.discoverCandidateDefinitions(sourceContentId)
        );
    }

    public AnimeMomentHookCandidateQueueResult queueCandidateByKey(
            Long sourceContentId,
            String requestedCandidateKey
    ) {
        if (requestedCandidateKey == null || requestedCandidateKey.isBlank()) {
            throw new IllegalArgumentException(
                    "Anime Moment Hook candidate key is required"
            );
        }

        AnimeMomentHookCandidateDefinition definition =
                pipelineService.discoverCandidateDefinitions(sourceContentId)
                        .stream()
                        .filter(candidate ->
                                requestedCandidateKey.equals(
                                        candidateKey(sourceContentId, candidate)
                                )
                        )
                        .findFirst()
                        .orElseThrow(() -> new IllegalArgumentException(
                                "Anime Moment Hook candidate not found: "
                                        + requestedCandidateKey
                        ));

        AnimeMomentHookBatchQueueResponse response =
                queueCandidateDefinitions(
                        sourceContentId,
                        List.of(definition)
                );

        return response.candidates().getFirst();
    }

    public AnimeMomentHookBatchQueueResponse queueCandidates(
            Long sourceContentId,
            List<CandidateMoment> candidates
    ) {
        if (candidates == null) {
            throw new IllegalArgumentException(
                    "At least one anime Moment Hook candidate is required"
            );
        }

        List<AnimeMomentHookCandidateDefinition> definitions =
                new ArrayList<>();

        for (int index = 0; index < candidates.size(); index++) {
            definitions.add(
                    AnimeMomentHookCandidateDefinition.legacy(
                            index,
                            candidates.get(index)
                    )
            );
        }

        return queueCandidateDefinitions(
                sourceContentId,
                definitions
        );
    }

    AnimeMomentHookBatchQueueResponse queueCandidateDefinitions(
            Long sourceContentId,
            List<AnimeMomentHookCandidateDefinition> definitions
    ) {
        if (sourceContentId == null) {
            throw new IllegalArgumentException(
                    "Source content ID is required"
            );
        }
        if (definitions == null || definitions.isEmpty()) {
            throw new IllegalArgumentException(
                    "At least one anime Moment Hook candidate is required"
            );
        }

        boolean externalEditorial =
                definitions.stream()
                        .allMatch(AnimeMomentHookCandidateDefinition::externalEditorial);

        List<AnimeMomentHookCandidateDefinition> orderedDefinitions =
                externalEditorial
                        ? definitions.stream()
                                .sorted(Comparator.comparingInt(
                                        AnimeMomentHookCandidateDefinition::sourceOrder
                                ))
                                .toList()
                        : definitions.stream()
                                .sorted(
                                        Comparator
                                                .<AnimeMomentHookCandidateDefinition, Integer>comparing(
                                                        definition ->
                                                                definition.candidate().interestScore(),
                                                        Comparator.nullsLast(Comparator.reverseOrder())
                                                )
                                                .thenComparing(definition ->
                                                        candidateKey(
                                                                sourceContentId,
                                                                definition
                                                        ))
                                )
                                .toList();

        List<AnimeMomentHookCandidateQueueResult> results =
                new ArrayList<>();

        int queuedOrExisting = 0;
        int planningFailed = 0;

        for (int orderedIndex = 0;
             orderedIndex < orderedDefinitions.size();
             orderedIndex++) {

            AnimeMomentHookCandidateDefinition definition =
                    orderedDefinitions.get(orderedIndex);

            int candidateIndex =
                    definition.externalEditorial()
                            ? definition.sourceOrder()
                            : orderedIndex;

            CandidateMoment candidate =
                    definition.candidate();

            String candidateKey =
                    candidateKey(
                            sourceContentId,
                            definition
                    );

            try {
                MediaProcessingJob existingJob =
                        mediaProcessingJobService.findCreativeJobForCandidate(
                                sourceContentId,
                                candidateKey
                        );

                boolean needsFreshPlan = existingJob != null
                        && existingJob.getStatus() != com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus.COMPLETED
                        && existingJob.getErrorMessage() != null
                        && !existingJob.getErrorMessage().isBlank();

                if (existingJob != null && !needsFreshPlan) {
                    if (existingJob.getStatus()
                            == com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus.PAUSED) {
                        existingJob = mediaProcessingJobService.resumeCreativeJobIfPaused(
                                existingJob.getId()
                        );
                    }

                    queuedOrExisting++;

                    String existingOutputName = null;
                    try {
                        existingOutputName =
                                mediaProcessingJobService
                                        .deserializeCreativeRenderRequest(existingJob)
                                        .outputName();
                    } catch (Exception ignored) {
                        // Status visibility must not fail because historical JSON is unreadable.
                    }

                    results.add(
                            new AnimeMomentHookCandidateQueueResult(
                                    existingJob.getCandidateIndex() == null
                                            ? candidateIndex
                                            : existingJob.getCandidateIndex(),
                                    candidate,
                                    candidateKey,
                                    existingJob.getId(),
                                    existingJob.getStatus(),
                                    existingOutputName,
                                    null,
                                    false
                            )
                    );

                    continue;
                }

                AnimeMomentHookPlanResponse plan =
                        pipelineService.createPlanForCandidateDefinition(
                                sourceContentId,
                                definition
                        );

                CreativeRenderRequest renderRequest =
                        withCandidateOutputName(
                                sourceContentId,
                                candidateIndex,
                                candidateKey,
                                plan.renderRequest()
                        );

                MediaProcessingJob mediaJob;
                if (existingJob != null) {
                    mediaJob = mediaProcessingJobService.replaceCreativeRequestAndRequeue(
                            existingJob.getId(),
                            renderRequest
                    );
                } else {
                    mediaJob = mediaProcessingJobService.enqueueCreative(
                            sourceContentId,
                            candidateKey,
                            candidateIndex,
                            renderRequest
                    );
                }

                queuedOrExisting++;

                results.add(
                        new AnimeMomentHookCandidateQueueResult(
                                candidateIndex,
                                candidate,
                                candidateKey,
                                mediaJob.getId(),
                                mediaJob.getStatus(),
                                renderRequest.outputName(),
                                null,
                                false
                        )
                );

                log.info(
                        "[ANIME-MOMENT-HOOK] Candidate queued/resolved. "
                                + "sourceContentId={}, candidateIndex={}, "
                                + "candidateKey={}, mediaJobId={}, mediaStatus={}",
                        sourceContentId,
                        candidateIndex,
                        candidateKey,
                        mediaJob.getId(),
                        mediaJob.getStatus()
                );

            } catch (Exception exception) {
                planningFailed++;

                String errorMessage =
                        exception.getMessage() != null
                                ? exception.getMessage()
                                : exception.getClass().getSimpleName();

                results.add(
                        new AnimeMomentHookCandidateQueueResult(
                                candidateIndex,
                                candidate,
                                candidateKey,
                                null,
                                null,
                                null,
                                errorMessage,
                                isTransientAiFailure(exception)
                        )
                );

                /*
                 * Candidate failures are isolated. A bad plan must not stop
                 * later candidates from reaching the persistent media queue.
                 */
                log.error(
                        "[ANIME-MOMENT-HOOK] Candidate planning/enqueue failed. "
                                + "sourceContentId={}, candidateIndex={}, "
                                + "candidateKey={}, error={}",
                        sourceContentId,
                        candidateIndex,
                        candidateKey,
                        errorMessage,
                        exception
                );
            }
        }

        return new AnimeMomentHookBatchQueueResponse(
                sourceContentId,
                orderedDefinitions.size(),
                queuedOrExisting,
                planningFailed,
                List.copyOf(results)
        );
    }

    private boolean isTransientAiFailure(Throwable throwable) {
        Throwable cursor = throwable;
        while (cursor != null) {
            if (cursor instanceof AiTransientException
                    || cursor instanceof AiRateLimitException) {
                return true;
            }
            cursor = cursor.getCause();
        }
        return false;
    }

    String candidateKey(
            Long sourceContentId,
            AnimeMomentHookCandidateDefinition definition
    ) {
        if (definition == null || definition.candidate() == null) {
            throw new IllegalArgumentException(
                    "Anime Moment Hook candidate definition is required"
            );
        }

        if (definition.candidateKey() != null
                && !definition.candidateKey().isBlank()) {
            return definition.candidateKey();
        }

        return candidateKey(
                sourceContentId,
                definition.candidate()
        );
    }

    String candidateKey(
            Long sourceContentId,
            CandidateMoment candidate
    ) {
        if (sourceContentId == null
                || candidate == null
                || candidate.segmentIds() == null
                || candidate.segmentIds().isEmpty()) {
            throw new IllegalArgumentException(
                    "Source content and candidate segment IDs are required"
            );
        }

        String segmentIdentity =
                candidate.segmentIds().stream()
                        .peek(segmentId -> {
                            if (segmentId == null) {
                                throw new IllegalArgumentException(
                                        "Candidate segment IDs cannot contain null"
                                );
                            }
                        })
                        .sorted()
                        .map(String::valueOf)
                        .collect(Collectors.joining(","));

        String material =
                sourceContentId
                        + "|MOMENT_HOOK|"
                        + segmentIdentity;

        try {
            MessageDigest digest =
                    MessageDigest.getInstance("SHA-256");

            return HexFormat.of().formatHex(
                    digest.digest(
                            material.getBytes(StandardCharsets.UTF_8)
                    )
            );
        } catch (NoSuchAlgorithmException exception) {
            throw new IllegalStateException(
                    "SHA-256 is unavailable",
                    exception
            );
        }
    }

    CreativeRenderRequest withCandidateOutputName(
            Long sourceContentId,
            int candidateIndex,
            String candidateKey,
            CreativeRenderRequest request
    ) {
        if (request == null) {
            throw new IllegalArgumentException(
                    "Creative render request is required"
            );
        }

        String shortKey =
                candidateKey.length() <= 8
                        ? candidateKey
                        : candidateKey.substring(0, 8);

        String outputName =
                "content-"
                        + sourceContentId
                        + "-moment-hook-candidate-"
                        + candidateIndex
                        + "-"
                        + shortKey
                        + ".mp4";

        return new CreativeRenderRequest(
                request.sourceUrl(),
                request.scenes(),
                outputName,
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                request.narrationPlaybackRate(),
                request.sourceDialogueWords(),
                request.videoShotEdits()
        );
    }
}
