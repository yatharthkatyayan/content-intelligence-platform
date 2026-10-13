package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageResponse;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageService;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptResponse;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptService;
import com.yatharth.contentplatform.content.moment.creative.CreativeFramingMode;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextResponse;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextService;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProvider;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeMomentHookFinalEditorialPlanService {

    public static final String FINAL_PLAN_VERSION = "anime-moment-hook-final-editorial-v2";

    private static final int MAX_TARGET_SHORT_SECONDS = 180;
    private static final int MAX_SCENES = 80;
    private static final int MAX_NARRATION_TEXT_LENGTH = 4000;
    private static final double RANGE_EPSILON_SECONDS = 0.01;
    private static final double MIN_VERIFIED_SOURCE_WORD_CONFIDENCE = 0.90;
    private static final int CAPTION_CONTEXT_WORDS = 8;
    private static final double UTTERANCE_CONTINUATION_GAP_SECONDS = 0.70;

    private static final String SOURCE_AUDIO = "SOURCE_AUDIO";
    private static final String NARRATION_OVER_SOURCE = "NARRATION_OVER_SOURCE";
    private static final String NARRATION_STATIC = "NARRATION_STATIC";

    private static final Set<String> ALLOWED_TYPES = Set.of(
            SOURCE_AUDIO,
            NARRATION_OVER_SOURCE,
            NARRATION_STATIC
    );

    private static final Set<String> ALLOWED_CAPTION_STYLES = Set.of(
            "NORMAL",
            "QUESTION",
            "EMPHASIS"
    );

    private final AnimeMomentHookFinalEditorialPlanRepository repository;
    private final AnimeEpisodeEditorialContextService editorialContextService;
    private final AnimeMomentHookEditorialPackageService editorialPackageService;
    private final AnimeMomentHookEditorialScriptService editorialScriptService;
    private final AnimeEpisodeIntelligenceProperties intelligenceProperties;
    private final ObjectMapper objectMapper;

    @Transactional
    public AnimeMomentHookFinalEditorialPlanResponse submit(
            Long sourceContentId,
            AnimeMomentHookFinalEditorialPlanSubmission submission
    ) {
        requireExternalEditorialMode();

        if (submission == null) {
            throw new IllegalArgumentException("Final editorial plan submission is required");
        }

        AnimeEpisodeEditorialContextResponse context =
                editorialContextService.get(sourceContentId);

        requireExact(
                submission.sourceFingerprint(),
                context.sourceFingerprint(),
                "sourceFingerprint"
        );
        requireExact(
                submission.contextFingerprint(),
                context.contextFingerprint(),
                "contextFingerprint"
        );

        String candidateKey = requiredText(
                submission.candidateKey(),
                "candidateKey"
        );

        AnimeMomentHookEditorialPackageResponse editorialPackage =
                editorialPackageService.getCurrent(sourceContentId);

        AnimeMomentHookEditorialPackageSubmission.Candidate candidate =
                currentCandidate(editorialPackage, candidateKey);

        AnimeMomentHookEditorialScriptResponse script =
                editorialScriptService.getCurrent(sourceContentId, candidateKey);

        validateSubmission(submission, context);

        String model = editorialModel();
        String candidateFingerprint = fingerprint(candidate);
        String scriptFingerprint = fingerprint(script.script());

        AnimeMomentHookFinalEditorialPlan entity = repository
                .findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndFinalPlanVersionAndModel(
                        sourceContentId,
                        context.sourceFingerprint(),
                        context.contextFingerprint(),
                        candidateKey,
                        FINAL_PLAN_VERSION,
                        model
                )
                .orElseGet(AnimeMomentHookFinalEditorialPlan::new);

        entity.setSourceContentId(sourceContentId);
        entity.setSourceFingerprint(context.sourceFingerprint());
        entity.setContextFingerprint(context.contextFingerprint());
        entity.setCandidateKey(candidateKey);
        entity.setEditorialPackageVersion(editorialPackage.packageVersion());
        entity.setScriptVersion(script.scriptVersion());
        entity.setFinalPlanVersion(FINAL_PLAN_VERSION);
        entity.setModel(model);
        entity.setCandidateFingerprint(candidateFingerprint);
        entity.setScriptFingerprint(scriptFingerprint);
        entity.setTargetShortSeconds(submission.targetShortSeconds());
        entity.setStoryStartSeconds(submission.storyStartSeconds());
        entity.setStoryEndSeconds(submission.storyEndSeconds());
        entity.setPlanJson(serialize(submission));

        AnimeMomentHookFinalEditorialPlan saved = repository.saveAndFlush(entity);

        log.info(
                "[ANIME-FINAL-EDITORIAL] Accepted final external editorial plan. sourceContentId={}, candidateKey={}, model={}, scenes={}, storyRange={}..{}",
                sourceContentId,
                candidateKey,
                model,
                submission.scenes().size(),
                format(submission.storyStartSeconds()),
                format(submission.storyEndSeconds())
        );

        return toResponse(saved, submission);
    }

    @Transactional(readOnly = true)
    public AnimeMomentHookFinalEditorialPlanResponse getCurrent(
            Long sourceContentId,
            String candidateKey
    ) {
        requireExternalEditorialMode();

        CurrentInputs inputs = currentInputs(sourceContentId, candidateKey);
        String model = editorialModel();

        AnimeMomentHookFinalEditorialPlan entity = repository
                .findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndFinalPlanVersionAndModel(
                        sourceContentId,
                        inputs.context().sourceFingerprint(),
                        inputs.context().contextFingerprint(),
                        candidateKey,
                        FINAL_PLAN_VERSION,
                        model
                )
                .orElseThrow(() -> new ResourceNotFoundException(
                        "No current final Moment Hook editorial plan exists for sourceContentId="
                                + sourceContentId
                                + ", candidateKey="
                                + candidateKey
                ));

        AnimeMomentHookFinalEditorialPlanSubmission plan = deserialize(entity.getPlanJson());
        validateFreshness(entity, inputs);
        validateSubmission(plan, inputs.context());

        return toResponse(entity, plan);
    }

    @Transactional(readOnly = true)
    public List<AnimeMomentHookFinalEditorialPlanResponse> getAllCurrent(
            Long sourceContentId
    ) {
        requireExternalEditorialMode();

        AnimeEpisodeEditorialContextResponse context =
                editorialContextService.get(sourceContentId);
        String model = editorialModel();

        List<AnimeMomentHookFinalEditorialPlan> entities = repository
                .findAllBySourceContentIdAndSourceFingerprintAndContextFingerprintAndFinalPlanVersionAndModelOrderByCandidateKeyAsc(
                        sourceContentId,
                        context.sourceFingerprint(),
                        context.contextFingerprint(),
                        FINAL_PLAN_VERSION,
                        model
                );

        List<AnimeMomentHookFinalEditorialPlanResponse> current = new ArrayList<>();
        for (AnimeMomentHookFinalEditorialPlan entity : entities) {
            CurrentInputs inputs = currentInputs(sourceContentId, entity.getCandidateKey());
            validateFreshness(entity, inputs);
            AnimeMomentHookFinalEditorialPlanSubmission plan = deserialize(entity.getPlanJson());
            validateSubmission(plan, context);
            current.add(toResponse(entity, plan));
        }

        return List.copyOf(current);
    }

    @Transactional(readOnly = true)
    public AnimeMomentHookCaptionVerificationContext captionVerificationContext(
            Long sourceContentId,
            String candidateKey
    ) {
        requireExternalEditorialMode();

        CurrentInputs inputs = currentInputs(sourceContentId, candidateKey);
        AnimeEpisodeEditorialContextResponse context = inputs.context();
        String model = editorialModel();

        AnimeMomentHookFinalEditorialPlan entity = repository
                .findFirstBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndModelOrderByUpdatedAtDesc(
                        sourceContentId,
                        context.sourceFingerprint(),
                        context.contextFingerprint(),
                        candidateKey,
                        model
                )
                .orElseThrow(() -> new ResourceNotFoundException(
                        "No final Moment Hook editorial plan exists for caption verification. sourceContentId="
                                + sourceContentId
                                + ", candidateKey="
                                + candidateKey
                ));

        validateFreshness(entity, inputs);
        AnimeMomentHookFinalEditorialPlanSubmission plan = deserialize(entity.getPlanJson());
        List<AnimeEpisodeEditorialContextResponse.Word> transcriptWords = context.transcript().words();

        List<AnimeMomentHookCaptionVerificationContext.SourceScene> sourceScenes =
                plan.scenes().stream()
                        .filter(scene -> SOURCE_AUDIO.equals(normalizedType(scene.type())))
                        .map(scene -> captionContextForScene(scene, transcriptWords))
                        .toList();

        return new AnimeMomentHookCaptionVerificationContext(
                sourceContentId,
                context.sourceFingerprint(),
                context.transcriptionConfigFingerprint(),
                context.contextFingerprint(),
                candidateKey,
                entity.getFinalPlanVersion(),
                sourceScenes
        );
    }

    private CurrentInputs currentInputs(
            Long sourceContentId,
            String candidateKey
    ) {
        String normalizedCandidateKey = requiredText(candidateKey, "candidateKey");

        AnimeEpisodeEditorialContextResponse context =
                editorialContextService.get(sourceContentId);
        AnimeMomentHookEditorialPackageResponse editorialPackage =
                editorialPackageService.getCurrent(sourceContentId);
        AnimeMomentHookEditorialPackageSubmission.Candidate candidate =
                currentCandidate(editorialPackage, normalizedCandidateKey);
        AnimeMomentHookEditorialScriptResponse script =
                editorialScriptService.getCurrent(sourceContentId, normalizedCandidateKey);

        return new CurrentInputs(
                context,
                editorialPackage,
                candidate,
                script,
                fingerprint(candidate),
                fingerprint(script.script())
        );
    }

    private AnimeMomentHookEditorialPackageSubmission.Candidate currentCandidate(
            AnimeMomentHookEditorialPackageResponse editorialPackage,
            String candidateKey
    ) {
        return editorialPackage.candidates().stream()
                .filter(candidate -> candidateKey.equals(candidate.candidateKey()))
                .findFirst()
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Candidate does not exist in the current external editorial package: "
                                + candidateKey
                ));
    }

    private void validateFreshness(
            AnimeMomentHookFinalEditorialPlan entity,
            CurrentInputs inputs
    ) {
        requireExact(
                entity.getEditorialPackageVersion(),
                inputs.editorialPackage().packageVersion(),
                "editorialPackageVersion"
        );
        requireExact(
                entity.getScriptVersion(),
                inputs.script().scriptVersion(),
                "scriptVersion"
        );
        requireExact(
                entity.getCandidateFingerprint(),
                inputs.candidateFingerprint(),
                "candidateFingerprint"
        );
        requireExact(
                entity.getScriptFingerprint(),
                inputs.scriptFingerprint(),
                "scriptFingerprint"
        );
    }

    private void validateSubmission(
            AnimeMomentHookFinalEditorialPlanSubmission submission,
            AnimeEpisodeEditorialContextResponse context
    ) {
        double episodeDurationSeconds = context.episodeDurationSeconds();
        int targetShortSeconds = requirePositiveInt(
                submission.targetShortSeconds(),
                "targetShortSeconds"
        );
        if (targetShortSeconds > MAX_TARGET_SHORT_SECONDS) {
            throw new IllegalArgumentException(
                    "Final editorial target exceeds "
                            + MAX_TARGET_SHORT_SECONDS
                            + " seconds"
            );
        }

        double storyStart = requireFiniteNonNegative(
                submission.storyStartSeconds(),
                "storyStartSeconds"
        );
        double storyEnd = requireFinitePositive(
                submission.storyEndSeconds(),
                "storyEndSeconds"
        );

        if (storyEnd <= storyStart) {
            throw new IllegalArgumentException(
                    "Final editorial storyEndSeconds must be greater than storyStartSeconds"
            );
        }
        if (storyEnd > episodeDurationSeconds + RANGE_EPSILON_SECONDS) {
            throw new IllegalArgumentException(
                    "Final editorial story range exceeds episode duration"
            );
        }

        List<AnimeMomentHookFinalEditorialPlanSubmission.Scene> scenes =
                submission.scenes() == null
                        ? List.of()
                        : submission.scenes();

        if (scenes.isEmpty()) {
            throw new IllegalArgumentException(
                    "Final editorial plan requires at least one scene"
            );
        }
        if (scenes.size() > MAX_SCENES) {
            throw new IllegalArgumentException(
                    "Final editorial plan exceeds maximum scene count: " + MAX_SCENES
            );
        }

        Set<Integer> orders = new HashSet<>();
        boolean hasSourceAudio = false;
        boolean hasNarration = false;
        int sourceReactionInsertCount = 0;
        double plannedDurationSeconds = 0.0;

        for (int expectedOrder = 0; expectedOrder < scenes.size(); expectedOrder++) {
            AnimeMomentHookFinalEditorialPlanSubmission.Scene scene = scenes.get(expectedOrder);
            if (scene == null) {
                throw new IllegalArgumentException("Final editorial scene cannot be null");
            }
            if (scene.order() == null || scene.order() != expectedOrder) {
                throw new IllegalArgumentException(
                        "Final editorial scenes must use contiguous zero-based order. expected="
                                + expectedOrder
                                + ", actual="
                                + scene.order()
                );
            }
            if (!orders.add(scene.order())) {
                throw new IllegalArgumentException(
                        "Duplicate final editorial scene order=" + scene.order()
                );
            }

            String type = normalizedType(scene.type());
            if (!ALLOWED_TYPES.contains(type)) {
                throw new IllegalArgumentException(
                        "Unsupported final editorial scene type=" + scene.type()
                );
            }

            validateFraming(scene.framing(), scene.order());
            validatePictureGrade(scene.pictureGrade(), scene.order());
            validateCaptionStyle(scene.captionStyle(), scene.order());
            validateManualShotEdits(scene, storyStart, storyEnd);

            if (SOURCE_AUDIO.equals(type)) {
                hasSourceAudio = true;
                double start = requireFiniteNonNegative(
                        scene.sourceStartTimeSeconds(),
                        "sourceStartTimeSeconds"
                );
                double end = requireFinitePositive(
                        scene.sourceEndTimeSeconds(),
                        "sourceEndTimeSeconds"
                );
                validateRangeInsideStory(scene.order(), start, end, storyStart, storyEnd);

                if (end - start < 0.35) {
                    throw new IllegalArgumentException(
                            "SOURCE_AUDIO scene is too short. order=" + scene.order()
                    );
                }
                if (!value(scene.narrationText()).isBlank()) {
                    throw new IllegalArgumentException(
                            "SOURCE_AUDIO scene cannot contain narrationText. order="
                                    + scene.order()
                    );
                }
                validateSourceDialogueVerification(
                        scene,
                        context
                );
                if (scene.videoReactionInsert() != null) {
                    sourceReactionInsertCount++;
                    if (sourceReactionInsertCount > 1) {
                        throw new IllegalArgumentException(
                                "Final plan supports at most one source visual reaction insert"
                        );
                    }
                    validateSourceReactionInsert(
                            scene.videoReactionInsert(), start, end,
                            storyStart, storyEnd, scene.order()
                    );
                }
                plannedDurationSeconds += end - start;
                continue;
            }

            hasNarration = true;
            if (scene.videoReactionInsert() != null) {
                throw new IllegalArgumentException(
                        "Source visual reaction insert requires SOURCE_AUDIO. order="
                                + scene.order()
                );
            }
            if (scene.sourceDialogueWords() != null && !scene.sourceDialogueWords().isEmpty()) {
                throw new IllegalArgumentException(
                        "Narration scene cannot contain sourceDialogueWords. order="
                                + scene.order()
                );
            }
            if (Boolean.TRUE.equals(scene.intentionalPartialStart())
                    || Boolean.TRUE.equals(scene.intentionalPartialEnd())) {
                throw new IllegalArgumentException(
                        "Narration scene cannot declare intentional partial utterance flags. order="
                                + scene.order()
                );
            }
            String narrationText = requiredText(
                    scene.narrationText(),
                    "narrationText"
            );
            if (narrationText.length() > MAX_NARRATION_TEXT_LENGTH) {
                throw new IllegalArgumentException(
                        "Narration text exceeds maximum length. order=" + scene.order()
                );
            }

            int durationSeconds = requirePositiveInt(
                    scene.durationSeconds(),
                    "durationSeconds"
            );

            if (NARRATION_OVER_SOURCE.equals(type)) {
                double start = requireFiniteNonNegative(
                        scene.sourceStartTimeSeconds(),
                        "sourceStartTimeSeconds"
                );
                double end = requireFinitePositive(
                        scene.sourceEndTimeSeconds(),
                        "sourceEndTimeSeconds"
                );
                validateRangeInsideStory(scene.order(), start, end, storyStart, storyEnd);

                double selectedSeconds = end - start;
                if (selectedSeconds + RANGE_EPSILON_SECONDS < durationSeconds) {
                    throw new IllegalArgumentException(
                            "NARRATION_OVER_SOURCE footage is shorter than narration. order="
                                    + scene.order()
                );
                }
                if (selectedSeconds > durationSeconds + 2.0) {
                    throw new IllegalArgumentException(
                            "NARRATION_OVER_SOURCE footage is unnecessarily longer than narration. order="
                                    + scene.order()
                    );
                }
            } else {
                double frameTime = requireFiniteNonNegative(
                        scene.sourceFrameTimeSeconds(),
                        "sourceFrameTimeSeconds"
                );
                if (frameTime < storyStart - RANGE_EPSILON_SECONDS
                        || frameTime > storyEnd + RANGE_EPSILON_SECONDS) {
                    throw new IllegalArgumentException(
                            "NARRATION_STATIC frame is outside final story range. order="
                                    + scene.order()
                    );
                }

            }

            plannedDurationSeconds += durationSeconds;
        }

        if (!hasSourceAudio) {
            throw new IllegalArgumentException(
                    "Final editorial plan must preserve at least one SOURCE_AUDIO scene"
            );
        }
        if (!hasNarration) {
            throw new IllegalArgumentException(
                    "Final editorial plan must contain original narration"
            );
        }
        if (plannedDurationSeconds > MAX_TARGET_SHORT_SECONDS + RANGE_EPSILON_SECONDS) {
            throw new IllegalArgumentException(
                    "Final editorial plan exceeds the 180-second Moment Hook ceiling: "
                            + format(plannedDurationSeconds)
            );
        }
        if (plannedDurationSeconds > targetShortSeconds + 5.0) {
            throw new IllegalArgumentException(
                    "Final editorial plan materially exceeds targetShortSeconds. planned="
                            + format(plannedDurationSeconds)
                            + ", target="
                            + targetShortSeconds
            );
        }
    }

    private void validateManualShotEdits(
            AnimeMomentHookFinalEditorialPlanSubmission.Scene scene,
            double storyStart, double storyEnd
    ) {
        var edits = scene.videoShotEdits();
        if (edits == null || edits.isEmpty()) {
            return;
        }
        if ("NARRATION_STATIC".equals(normalizedType(scene.type()))) {
            throw new IllegalArgumentException(
                    "Manual shot edits require moving source video. order=" + scene.order());
        }
        if (edits.size() > 24) {
            throw new IllegalArgumentException("Too many manual shot edits. order=" + scene.order());
        }
        double sourceStart = requireFiniteNonNegative(
                scene.sourceStartTimeSeconds(), "sourceStartTimeSeconds");
        double sourceEnd = requireFinitePositive(
                scene.sourceEndTimeSeconds(), "sourceEndTimeSeconds");
        // The narration materializer clamps selected video to the requested
        // duration. Approved edits must cover that actual executable interval.
        double materializedEnd = "NARRATION_OVER_SOURCE".equals(normalizedType(scene.type()))
                ? sourceStart + requirePositiveInt(scene.durationSeconds(), "durationSeconds")
                : sourceEnd;
        double position = sourceStart;
        for (var edit : edits) {
            if (edit == null) {
                throw new IllegalArgumentException("Null approved shot edit. order=" + scene.order());
            }
            double start = requireFiniteNonNegative(edit.startTimeSeconds(), "shotEdit.start");
            double end = requireFinitePositive(edit.endTimeSeconds(), "shotEdit.end");
            if (Math.abs(start - position) > 0.001 || end <= start + 0.02
                    || end > materializedEnd + 0.001
                    || start < storyStart - RANGE_EPSILON_SECONDS
                    || end > storyEnd + RANGE_EPSILON_SECONDS) {
                throw new IllegalArgumentException(
                        "Manual shot edits must partition the materialized source clip exactly. order="
                                + scene.order());
            }
            String framing = value(edit.framing()).toUpperCase(Locale.ROOT);
            if (!Set.of("FIT_BLUR", "PORTRAIT_LEFT", "PORTRAIT_CENTER",
                    "PORTRAIT_RIGHT", "SQUARE_CINEMA").contains(framing)) {
                throw new IllegalArgumentException(
                        "Unsupported manual shot edit framing. order=" + scene.order());
            }
            if (edit.motion() != null && !"STATIC".equals(edit.motion())) {
                throw new IllegalArgumentException(
                        "Only STATIC original-shot edits are approved. order=" + scene.order());
            }
            if ("FIT_BLUR".equals(framing)) {
                if (edit.focusX() != null) {
                    throw new IllegalArgumentException(
                            "FIT_BLUR must not specify focusX. order=" + scene.order());
                }
            } else if ("SQUARE_CINEMA".equals(framing)) {
                if (edit.focusX() != null && (!Double.isFinite(edit.focusX())
                        || edit.focusX() < 0 || edit.focusX() > 1)) {
                    throw new IllegalArgumentException(
                            "SQUARE_CINEMA focusX must be 0..1 when provided. order=" + scene.order());
                }
            } else if (edit.focusX() == null || !Double.isFinite(edit.focusX())
                    || edit.focusX() < 0 || edit.focusX() > 1) {
                throw new IllegalArgumentException(
                        "Manual portrait shot focusX must be 0..1. order=" + scene.order());
            }
            position = end;
        }
        if (Math.abs(position - materializedEnd) > 0.001) {
            throw new IllegalArgumentException(
                    "Manual shot edits must cover the entire moving scene. order=" + scene.order());
        }
    }

    private void validateSourceReactionInsert(
            AnimeMomentHookFinalEditorialPlanSubmission.SourceReactionInsert insert,
            double sourceStart, double sourceEnd,
            double storyStart, double storyEnd, int sceneOrder
    ) {
        double destinationStart = requireFiniteNonNegative(
                insert.destinationStartTimeSeconds(), "reaction.destinationStartTimeSeconds"
        );
        double destinationEnd = requireFinitePositive(
                insert.destinationEndTimeSeconds(), "reaction.destinationEndTimeSeconds"
        );
        double visualStart = requireFiniteNonNegative(
                insert.visualSourceStartTimeSeconds(), "reaction.visualSourceStartTimeSeconds"
        );
        double duration = destinationEnd - destinationStart;
        if (duration < 0.2 || duration > 6.0
                || destinationStart < sourceStart
                || destinationEnd > sourceEnd + 1e-6) {
            throw new IllegalArgumentException(
                    "SOURCE_AUDIO reaction insert must be 0.2–6s inside its exact source clip. order="
                            + sceneOrder
            );
        }
        if (visualStart < storyStart || visualStart + duration > storyEnd + 1e-6) {
            throw new IllegalArgumentException(
                    "SOURCE_AUDIO reaction visual must remain inside the validated original story. order="
                            + sceneOrder
            );
        }
        if (!"PORTRAIT_CENTER".equals(insert.framing())
                && !"FIT_BLUR".equals(insert.framing())) {
            throw new IllegalArgumentException(
                    "SOURCE_AUDIO reaction framing must be PORTRAIT_CENTER or FIT_BLUR"
            );
        }
    }

    private void validateSourceDialogueVerification(
            AnimeMomentHookFinalEditorialPlanSubmission.Scene scene,
            AnimeEpisodeEditorialContextResponse context
    ) {
        List<AnimeEpisodeEditorialContextResponse.Word> transcriptWords =
                context.transcript().words();
        List<AnimeEpisodeEditorialContextResponse.Word> expected = overlappingWords(
                transcriptWords,
                scene.sourceStartTimeSeconds(),
                scene.sourceEndTimeSeconds()
        );

        List<AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord> supplied =
                scene.sourceDialogueWords() == null
                        ? List.of()
                        : scene.sourceDialogueWords();

        // Fail-closed manifest is also necessary for P03 corrections where
        // immutable raw WhisperX has the WRONG number or timing of words,
        // e.g. source119 "Granted for last!" -> "Granite Blast!".
        // It must match exact source fingerprint, clip window, text, native
        // clocks and per-word identity before normal indexed validation can
        // be bypassed. All other clips keep the strict raw gate below.
        if (ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                context.sourceContentId(),
                context.sourceFingerprint(),
                scene
        )) {
            return;
        }

        if (expected.isEmpty()) {
            if (!supplied.isEmpty()) {
                throw new IllegalArgumentException(
                        "SOURCE_AUDIO scene supplies caption words but WhisperX has no words in the scene. order="
                                + scene.order()
                );
            }
            return;
        }

        if (supplied.size() != expected.size()) {
            throw new IllegalArgumentException(
                    "SOURCE_AUDIO scene must verify every WhisperX word that will be displayed. order="
                            + scene.order()
                            + ", expectedWords="
                            + expected.size()
                            + ", suppliedWords="
                            + supplied.size()
            );
        }

        for (int index = 0; index < expected.size(); index++) {
            AnimeEpisodeEditorialContextResponse.Word authoritative = expected.get(index);
            AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord verified = supplied.get(index);

            if (verified == null) {
                throw new IllegalArgumentException(
                        "SOURCE_AUDIO verified word cannot be null. order="
                                + scene.order()
                                + ", index="
                                + index
                );
            }
            if (verified.wordIndex() == null
                    || verified.wordIndex() != authoritative.wordIndex()) {
                throw new IllegalArgumentException(
                        "SOURCE_AUDIO verified wordIndex does not match WhisperX. order="
                                + scene.order()
                                + ", expected="
                                + authoritative.wordIndex()
                                + ", actual="
                                + verified.wordIndex()
                );
            }
            if (!java.util.Objects.equals(
                    verified.originalText(),
                    authoritative.originalText()
            )) {
                throw new IllegalArgumentException(
                        "SOURCE_AUDIO verified originalText does not match WhisperX. order="
                                + scene.order()
                                + ", wordIndex="
                                + authoritative.wordIndex()
                );
            }
            requireExactTiming(
                    verified.startTimeSeconds(),
                    authoritative.startTimeSeconds(),
                    "startTimeSeconds",
                    scene.order(),
                    authoritative.wordIndex()
            );
            requireExactTiming(
                    verified.endTimeSeconds(),
                    authoritative.endTimeSeconds(),
                    "endTimeSeconds",
                    scene.order(),
                    authoritative.wordIndex()
            );

            String verifiedText = requiredText(
                    verified.verifiedText(),
                    "verifiedText"
            );
            if (verified.confidence() == null
                    || !Double.isFinite(verified.confidence())
                    || verified.confidence() < MIN_VERIFIED_SOURCE_WORD_CONFIDENCE
                    || verified.confidence() > 1.0) {
                throw new IllegalArgumentException(
                        "SOURCE_AUDIO verified word confidence must be between "
                                + MIN_VERIFIED_SOURCE_WORD_CONFIDENCE
                                + " and 1.0. order="
                                + scene.order()
                                + ", wordIndex="
                                + authoritative.wordIndex()
                );
            }
            if (verifiedText.length() > 500) {
                throw new IllegalArgumentException(
                        "SOURCE_AUDIO verifiedText is unreasonably long. order="
                                + scene.order()
                                + ", wordIndex="
                                + authoritative.wordIndex()
                );
            }
            if (Boolean.FALSE.equals(verified.display())
                    && value(verified.reason()).isBlank()) {
                throw new IllegalArgumentException(
                        "Suppressed SOURCE_AUDIO word requires a reason. order="
                                + scene.order()
                                + ", wordIndex="
                                + authoritative.wordIndex()
                );
            }
        }

        validateSourceDialogueBoundaries(scene, transcriptWords, expected, supplied);
    }

    private void validateSourceDialogueBoundaries(
            AnimeMomentHookFinalEditorialPlanSubmission.Scene scene,
            List<AnimeEpisodeEditorialContextResponse.Word> transcriptWords,
            List<AnimeEpisodeEditorialContextResponse.Word> expected,
            List<AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord> supplied
    ) {
        if (expected.isEmpty()) {
            return;
        }

        AnimeEpisodeEditorialContextResponse.Word first = expected.getFirst();
        AnimeEpisodeEditorialContextResponse.Word last = expected.getLast();
        AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord lastVerified =
                supplied.stream()
                        .filter(word -> !Boolean.FALSE.equals(word.display()))
                        .reduce((left, right) -> right)
                        .orElse(supplied.getLast());

        if (first.startTimeSeconds() < scene.sourceStartTimeSeconds() - RANGE_EPSILON_SECONDS
                && !Boolean.TRUE.equals(scene.intentionalPartialStart())) {
            throw new IllegalArgumentException(
                    "SOURCE_AUDIO scene begins inside an active WhisperX word. order="
                            + scene.order()
            );
        }
        if (last.endTimeSeconds() > scene.sourceEndTimeSeconds() + RANGE_EPSILON_SECONDS
                && !Boolean.TRUE.equals(scene.intentionalPartialEnd())) {
            throw new IllegalArgumentException(
                    "SOURCE_AUDIO scene ends inside an active WhisperX word. order="
                            + scene.order()
            );
        }

        int firstPosition = transcriptPosition(transcriptWords, first.wordIndex());
        if (firstPosition > 0 && !Boolean.TRUE.equals(scene.intentionalPartialStart())) {
            AnimeEpisodeEditorialContextResponse.Word previous = transcriptWords.get(firstPosition - 1);
            double gap = Math.max(
                    0.0,
                    first.startTimeSeconds() - previous.endTimeSeconds()
            );
            if (gap <= UTTERANCE_CONTINUATION_GAP_SECONDS
                    && !endsTerminalPunctuation(previous.effectiveText())) {
                throw new IllegalArgumentException(
                        "SOURCE_AUDIO scene appears to begin mid-utterance. order="
                                + scene.order()
                                + ", previousWordIndex="
                                + previous.wordIndex()
                                + ". Expand the source range or explicitly mark intentionalPartialStart=true."
                );
            }
        }

        if (!Boolean.TRUE.equals(scene.intentionalPartialEnd())) {
            if (!endsTerminalPunctuation(lastVerified.verifiedText())) {
                throw new IllegalArgumentException(
                        "SOURCE_AUDIO scene must end on a complete verified utterance. order="
                                + scene.order()
                                + ", lastWordIndex="
                                + last.wordIndex()
                                + ", lastText='"
                                + lastVerified.verifiedText()
                                + "'. Expand the source range or explicitly mark intentionalPartialEnd=true."
                );
            }

            int lastPosition = transcriptPosition(transcriptWords, last.wordIndex());
            if (lastPosition >= 0 && lastPosition + 1 < transcriptWords.size()) {
                AnimeEpisodeEditorialContextResponse.Word next = transcriptWords.get(lastPosition + 1);
                double gap = Math.max(
                        0.0,
                        next.startTimeSeconds() - last.endTimeSeconds()
                );
                if (gap <= UTTERANCE_CONTINUATION_GAP_SECONDS
                        && endsContinuationPunctuation(lastVerified.verifiedText())) {
                    throw new IllegalArgumentException(
                            "SOURCE_AUDIO scene ends on continuation punctuation while dialogue continues. order="
                                    + scene.order()
                                    + ", lastWordIndex="
                                    + last.wordIndex()
                    );
                }
            }
        }
    }

    private void requireExactTiming(
            Double submitted,
            double authoritative,
            String field,
            int sceneOrder,
            int wordIndex
    ) {
        if (submitted == null
                || !Double.isFinite(submitted)
                || Math.abs(submitted - authoritative) > 0.001) {
            throw new IllegalArgumentException(
                    "SOURCE_AUDIO verified "
                            + field
                            + " must match WhisperX exactly. order="
                            + sceneOrder
                            + ", wordIndex="
                            + wordIndex
                            + ", expected="
                            + format(authoritative)
                            + ", actual="
                            + submitted
            );
        }
    }

    private List<AnimeEpisodeEditorialContextResponse.Word> overlappingWords(
            List<AnimeEpisodeEditorialContextResponse.Word> transcriptWords,
            double start,
            double end
    ) {
        if (transcriptWords == null || transcriptWords.isEmpty()) {
            return List.of();
        }
        return transcriptWords.stream()
                .filter(word -> word != null)
                .filter(word -> word.endTimeSeconds() > start)
                .filter(word -> word.startTimeSeconds() < end)
                .sorted(java.util.Comparator
                        .comparingDouble(AnimeEpisodeEditorialContextResponse.Word::startTimeSeconds)
                        .thenComparingInt(AnimeEpisodeEditorialContextResponse.Word::wordIndex))
                .toList();
    }

    private AnimeMomentHookCaptionVerificationContext.SourceScene captionContextForScene(
            AnimeMomentHookFinalEditorialPlanSubmission.Scene scene,
            List<AnimeEpisodeEditorialContextResponse.Word> transcriptWords
    ) {
        List<AnimeEpisodeEditorialContextResponse.Word> sceneWords = overlappingWords(
                transcriptWords,
                scene.sourceStartTimeSeconds(),
                scene.sourceEndTimeSeconds()
        );

        int firstPosition = sceneWords.isEmpty()
                ? insertionPosition(transcriptWords, scene.sourceStartTimeSeconds())
                : transcriptPosition(transcriptWords, sceneWords.getFirst().wordIndex());
        int lastPosition = sceneWords.isEmpty()
                ? Math.max(-1, firstPosition - 1)
                : transcriptPosition(transcriptWords, sceneWords.getLast().wordIndex());

        int beforeStart = Math.max(0, firstPosition - CAPTION_CONTEXT_WORDS);
        int afterEnd = Math.min(
                transcriptWords.size(),
                lastPosition + 1 + CAPTION_CONTEXT_WORDS
        );

        List<AnimeMomentHookCaptionVerificationContext.Word> preceding =
                transcriptWords.subList(beforeStart, Math.max(beforeStart, firstPosition))
                        .stream()
                        .map(this::toCaptionContextWord)
                        .toList();
        List<AnimeMomentHookCaptionVerificationContext.Word> selected =
                sceneWords.stream()
                        .map(this::toCaptionContextWord)
                        .toList();
        List<AnimeMomentHookCaptionVerificationContext.Word> following =
                transcriptWords.subList(
                                Math.min(transcriptWords.size(), lastPosition + 1),
                                Math.max(
                                        Math.min(transcriptWords.size(), lastPosition + 1),
                                        afterEnd
                                )
                        )
                        .stream()
                        .map(this::toCaptionContextWord)
                        .toList();

        boolean partialStart = likelyPartialStart(
                scene,
                transcriptWords,
                sceneWords
        );
        boolean partialEnd = likelyPartialEnd(
                scene,
                transcriptWords,
                sceneWords
        );

        String note;
        if (partialStart && partialEnd) {
            note = "Planned source range likely begins and ends mid-utterance.";
        } else if (partialStart) {
            note = "Planned source range likely begins mid-utterance.";
        } else if (partialEnd) {
            note = "Planned source range likely ends before the utterance is complete.";
        } else {
            note = "No obvious Whisper-timing boundary issue detected; GPT must still verify wording and punctuation.";
        }

        return new AnimeMomentHookCaptionVerificationContext.SourceScene(
                scene.order(),
                scene.sourceStartTimeSeconds(),
                scene.sourceEndTimeSeconds(),
                value(scene.storyPurpose()),
                preceding,
                selected,
                following,
                partialStart,
                partialEnd,
                note
        );
    }

    private AnimeMomentHookCaptionVerificationContext.Word toCaptionContextWord(
            AnimeEpisodeEditorialContextResponse.Word word
    ) {
        return new AnimeMomentHookCaptionVerificationContext.Word(
                word.wordIndex(),
                word.originalText(),
                word.effectiveText(),
                word.startTimeSeconds(),
                word.endTimeSeconds(),
                word.whisperConfidence(),
                word.corrected(),
                word.correctionConfidence(),
                word.correctionReason(),
                word.correctionModel()
        );
    }

    private boolean likelyPartialStart(
            AnimeMomentHookFinalEditorialPlanSubmission.Scene scene,
            List<AnimeEpisodeEditorialContextResponse.Word> transcriptWords,
            List<AnimeEpisodeEditorialContextResponse.Word> sceneWords
    ) {
        if (sceneWords.isEmpty()) {
            return false;
        }
        AnimeEpisodeEditorialContextResponse.Word first = sceneWords.getFirst();
        if (first.startTimeSeconds() < scene.sourceStartTimeSeconds() - RANGE_EPSILON_SECONDS) {
            return true;
        }
        int position = transcriptPosition(transcriptWords, first.wordIndex());
        if (position <= 0) {
            return false;
        }
        AnimeEpisodeEditorialContextResponse.Word previous = transcriptWords.get(position - 1);
        double gap = Math.max(0.0, first.startTimeSeconds() - previous.endTimeSeconds());
        return gap <= UTTERANCE_CONTINUATION_GAP_SECONDS
                && !endsTerminalPunctuation(previous.effectiveText());
    }

    private boolean likelyPartialEnd(
            AnimeMomentHookFinalEditorialPlanSubmission.Scene scene,
            List<AnimeEpisodeEditorialContextResponse.Word> transcriptWords,
            List<AnimeEpisodeEditorialContextResponse.Word> sceneWords
    ) {
        if (sceneWords.isEmpty()) {
            return false;
        }
        AnimeEpisodeEditorialContextResponse.Word last = sceneWords.getLast();
        if (last.endTimeSeconds() > scene.sourceEndTimeSeconds() + RANGE_EPSILON_SECONDS) {
            return true;
        }
        int position = transcriptPosition(transcriptWords, last.wordIndex());
        if (position < 0 || position + 1 >= transcriptWords.size()) {
            return !endsTerminalPunctuation(last.effectiveText());
        }
        AnimeEpisodeEditorialContextResponse.Word next = transcriptWords.get(position + 1);
        double gap = Math.max(0.0, next.startTimeSeconds() - last.endTimeSeconds());
        return gap <= UTTERANCE_CONTINUATION_GAP_SECONDS
                && !endsTerminalPunctuation(last.effectiveText());
    }

    private int transcriptPosition(
            List<AnimeEpisodeEditorialContextResponse.Word> words,
            int wordIndex
    ) {
        for (int index = 0; index < words.size(); index++) {
            if (words.get(index).wordIndex() == wordIndex) {
                return index;
            }
        }
        return -1;
    }

    private int insertionPosition(
            List<AnimeEpisodeEditorialContextResponse.Word> words,
            double timeSeconds
    ) {
        for (int index = 0; index < words.size(); index++) {
            if (words.get(index).startTimeSeconds() >= timeSeconds) {
                return index;
            }
        }
        return words.size();
    }

    private boolean endsTerminalPunctuation(String text) {
        String normalized = value(text);
        return normalized.matches(".*[.!?][\\\"'’)]*$");
    }

    private boolean endsContinuationPunctuation(String text) {
        String normalized = value(text);
        return normalized.matches(".*[,;:—–-][\\\"'’)]*$")
                || normalized.matches(".*\\.{2,}[\\\"'’)]*$");
    }

    private void validateRangeInsideStory(
            int order,
            double start,
            double end,
            double storyStart,
            double storyEnd
    ) {
        if (end <= start) {
            throw new IllegalArgumentException(
                    "Final editorial source range must have end > start. order=" + order
            );
        }
        if (start < storyStart - RANGE_EPSILON_SECONDS
                || end > storyEnd + RANGE_EPSILON_SECONDS) {
            throw new IllegalArgumentException(
                    "Final editorial source range escapes revised story range. order=" + order
            );
        }
    }

    private void validateFraming(String framing, int order) {
        String normalized = requiredText(framing, "framing").toUpperCase(Locale.ROOT);
        try {
            CreativeFramingMode.valueOf(normalized);
        } catch (IllegalArgumentException exception) {
            throw new IllegalArgumentException(
                    "Unsupported final editorial framing=" + framing + ", order=" + order
            );
        }
    }

    private void validatePictureGrade(String grade, int order) {
        if (grade == null) {
            return; // Existing global/request grade is preserved.
        }
        if (!Set.of(
                "NONE",
                "PREMIUM_SDR_LIGHT",
                "PREMIUM_SDR_CINEMATIC",
                "PREMIUM_SDR_RICH",
                "PREMIUM_SDR_BOLD",
                "PREMIUM_SDR_DEEP",
                "PREMIUM_SDR_VIVID",
                "PREMIUM_SDR_COOL_DRAMA",
                "PREMIUM_SDR_WARM_DRAMA",
                "PREMIUM_SDR_MAX_RICH"
        ).contains(grade)) {
            throw new IllegalArgumentException(
                    "Unsupported final editorial scene pictureGrade=" + grade
                            + ", order=" + order
            );
        }
    }

    private void validateCaptionStyle(String captionStyle, int order) {
        String normalized = value(captionStyle).toUpperCase(Locale.ROOT);
        if (normalized.isBlank()) {
            return;
        }
        if (!ALLOWED_CAPTION_STYLES.contains(normalized)) {
            throw new IllegalArgumentException(
                    "Unsupported final editorial captionStyle="
                            + captionStyle
                            + ", order="
                            + order
            );
        }
    }

    private String normalizedType(String type) {
        return requiredText(type, "type").toUpperCase(Locale.ROOT);
    }

    private void requireExternalEditorialMode() {
        if (intelligenceProperties.providerOrDefault()
                != AnimeEpisodeIntelligenceProvider.EXTERNAL) {
            throw new IllegalStateException(
                    "Final GPT editorial plans are authoritative only when content.anime.intelligence.provider=EXTERNAL"
            );
        }
    }

    private String editorialModel() {
        String model = value(intelligenceProperties.externalModel());
        return model.isBlank() ? "external-editorial" : model;
    }

    private String serialize(AnimeMomentHookFinalEditorialPlanSubmission plan) {
        try {
            return objectMapper.writeValueAsString(plan);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to serialize final Moment Hook editorial plan",
                    exception
            );
        }
    }

    private AnimeMomentHookFinalEditorialPlanSubmission deserialize(String json) {
        try {
            return objectMapper.readValue(
                    json,
                    AnimeMomentHookFinalEditorialPlanSubmission.class
            );
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to deserialize final Moment Hook editorial plan",
                    exception
            );
        }
    }

    private String fingerprint(Object value) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            digest.update(objectMapper.writeValueAsBytes(value));
            return java.util.HexFormat.of().formatHex(digest.digest());
        } catch (NoSuchAlgorithmException | JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to fingerprint final editorial dependency",
                    exception
            );
        }
    }

    private AnimeMomentHookFinalEditorialPlanResponse toResponse(
            AnimeMomentHookFinalEditorialPlan entity,
            AnimeMomentHookFinalEditorialPlanSubmission plan
    ) {
        return new AnimeMomentHookFinalEditorialPlanResponse(
                entity.getSourceContentId(),
                entity.getSourceFingerprint(),
                entity.getContextFingerprint(),
                entity.getCandidateKey(),
                entity.getEditorialPackageVersion(),
                entity.getScriptVersion(),
                entity.getFinalPlanVersion(),
                entity.getModel(),
                entity.getCandidateFingerprint(),
                entity.getScriptFingerprint(),
                entity.getTargetShortSeconds(),
                entity.getStoryStartSeconds(),
                entity.getStoryEndSeconds(),
                plan,
                entity.getCreatedAt(),
                entity.getUpdatedAt()
        );
    }

    private void requireExact(String actual, String expected, String field) {
        if (actual == null || !actual.equals(expected)) {
            throw new IllegalArgumentException(
                    field + " does not match the current authoritative editorial context"
            );
        }
    }

    private String requiredText(String value, String field) {
        String normalized = value(value);
        if (normalized.isBlank()) {
            throw new IllegalArgumentException(field + " is required");
        }
        return normalized;
    }

    private int requirePositiveInt(Integer value, String field) {
        if (value == null || value <= 0) {
            throw new IllegalArgumentException(field + " must be positive");
        }
        return value;
    }

    private double requireFiniteNonNegative(Double value, String field) {
        if (value == null || !Double.isFinite(value) || value < 0.0) {
            throw new IllegalArgumentException(field + " must be finite and non-negative");
        }
        return value;
    }

    private double requireFinitePositive(Double value, String field) {
        if (value == null || !Double.isFinite(value) || value <= 0.0) {
            throw new IllegalArgumentException(field + " must be finite and positive");
        }
        return value;
    }

    private String value(String text) {
        return text == null ? "" : text.trim();
    }

    private String format(double value) {
        return String.format(Locale.ROOT, "%.3f", value);
    }

    private record CurrentInputs(
            AnimeEpisodeEditorialContextResponse context,
            AnimeMomentHookEditorialPackageResponse editorialPackage,
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate,
            AnimeMomentHookEditorialScriptResponse script,
            String candidateFingerprint,
            String scriptFingerprint
    ) {
    }
}
