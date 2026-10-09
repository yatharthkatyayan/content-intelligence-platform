package com.yatharth.contentplatform.content.anime.moment.script.editorial;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageResponse;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageService;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeMomentHookEditorialScriptService {

    public static final String SCRIPT_VERSION = "anime-moment-hook-editorial-script-v1";

    private static final int MAX_TARGET_SHORT_SECONDS = 180;
    private static final int MAX_BEATS = 80;
    private static final int MAX_NARRATION_BEATS_PER_GAP = 8;
    private static final int MAX_TEXT_LENGTH = 4000;
    private static final Pattern MACHINE_KEY_PATTERN = Pattern.compile(
            "[a-z0-9][a-z0-9._-]{0,119}"
    );

    private static final String SOURCE_AUDIO = "SOURCE_AUDIO";
    private static final String NARRATION = "NARRATION";

    private final AnimeMomentHookEditorialScriptRepository scriptRepository;
    private final AnimeMomentHookEditorialPackageService editorialPackageService;
    private final AnimeEpisodeIntelligenceProperties intelligenceProperties;
    private final ObjectMapper objectMapper;

    @Transactional
    public AnimeMomentHookEditorialScriptResponse submit(
            Long sourceContentId,
            AnimeMomentHookEditorialScriptSubmission submission
    ) {
        if (submission == null) {
            throw new IllegalArgumentException(
                    "Moment Hook editorial script submission is required"
            );
        }

        AnimeMomentHookEditorialPackageResponse editorialPackage =
                editorialPackageService.getCurrent(sourceContentId);

        requireExact(
                submission.sourceFingerprint(),
                editorialPackage.sourceFingerprint(),
                "sourceFingerprint"
        );
        requireExact(
                submission.contextFingerprint(),
                editorialPackage.contextFingerprint(),
                "contextFingerprint"
        );

        String candidateKey = requiredMachineKey(
                submission.candidateKey(),
                "candidateKey"
        );

        AnimeMomentHookEditorialPackageSubmission.Candidate candidate =
                findCandidate(editorialPackage, candidateKey);

        validateScript(submission, candidate);

        String model = editorialModel();

        AnimeMomentHookEditorialScript entity = scriptRepository
                .findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndScriptVersionAndModel(
                        sourceContentId,
                        editorialPackage.sourceFingerprint(),
                        editorialPackage.contextFingerprint(),
                        candidateKey,
                        SCRIPT_VERSION,
                        model
                )
                .orElseGet(AnimeMomentHookEditorialScript::new);

        entity.setSourceContentId(sourceContentId);
        entity.setSourceFingerprint(editorialPackage.sourceFingerprint());
        entity.setContextFingerprint(editorialPackage.contextFingerprint());
        entity.setCandidateKey(candidateKey);
        entity.setEditorialPackageVersion(editorialPackage.packageVersion());
        entity.setScriptVersion(SCRIPT_VERSION);
        entity.setModel(model);
        entity.setTargetShortSeconds(submission.targetShortSeconds());
        entity.setScriptJson(serialize(submission));

        AnimeMomentHookEditorialScript saved = scriptRepository.saveAndFlush(entity);

        log.info(
                "[ANIME-EDITORIAL-SCRIPT] Accepted script. sourceContentId={}, candidateKey={}, contextFingerprint={}, model={}, beats={}",
                sourceContentId,
                candidateKey,
                editorialPackage.contextFingerprint(),
                model,
                submission.beats().size()
        );

        return toResponse(saved, submission);
    }

    @Transactional(readOnly = true)
    public AnimeMomentHookEditorialScriptResponse getCurrent(
            Long sourceContentId,
            String candidateKey
    ) {
        AnimeMomentHookEditorialPackageResponse editorialPackage =
                editorialPackageService.getCurrent(sourceContentId);

        String normalizedCandidateKey = requiredMachineKey(
                candidateKey,
                "candidateKey"
        );

        findCandidate(editorialPackage, normalizedCandidateKey);

        AnimeMomentHookEditorialScript entity = scriptRepository
                .findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndScriptVersionAndModel(
                        sourceContentId,
                        editorialPackage.sourceFingerprint(),
                        editorialPackage.contextFingerprint(),
                        normalizedCandidateKey,
                        SCRIPT_VERSION,
                        editorialModel()
                )
                .orElseThrow(() -> new ResourceNotFoundException(
                        "No current Moment Hook editorial script exists for sourceContentId="
                                + sourceContentId
                                + ", candidateKey=" + normalizedCandidateKey
                ));

        return toResponse(entity, deserialize(entity.getScriptJson()));
    }

    @Transactional(readOnly = true)
    public List<AnimeMomentHookEditorialScriptResponse> getAllCurrent(
            Long sourceContentId
    ) {
        AnimeMomentHookEditorialPackageResponse editorialPackage =
                editorialPackageService.getCurrent(sourceContentId);

        Set<String> currentCandidateKeys = editorialPackage.candidates().stream()
                .map(AnimeMomentHookEditorialPackageSubmission.Candidate::candidateKey)
                .collect(java.util.stream.Collectors.toSet());

        return scriptRepository
                .findAllBySourceContentIdAndSourceFingerprintAndContextFingerprintAndScriptVersionAndModelOrderByCandidateKeyAsc(
                        sourceContentId,
                        editorialPackage.sourceFingerprint(),
                        editorialPackage.contextFingerprint(),
                        SCRIPT_VERSION,
                        editorialModel()
                )
                .stream()
                .filter(entity -> currentCandidateKeys.contains(entity.getCandidateKey()))
                .map(entity -> toResponse(
                        entity,
                        deserialize(entity.getScriptJson())
                ))
                .toList();
    }

    private void validateScript(
            AnimeMomentHookEditorialScriptSubmission submission,
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate
    ) {
        requiredText(submission.title(), "title");
        requiredText(submission.openingStrategy(), "openingStrategy");
        requiredText(submission.spoilerPolicy(), "spoilerPolicy");
        requiredText(submission.closingStrategy(), "closingStrategy");

        if (submission.targetShortSeconds() == null
                || submission.targetShortSeconds() <= 0
                || submission.targetShortSeconds() > MAX_TARGET_SHORT_SECONDS) {
            throw new IllegalArgumentException(
                    "targetShortSeconds must be between 1 and "
                            + MAX_TARGET_SHORT_SECONDS
            );
        }

        if (candidate.targetShortSeconds() != null
                && submission.targetShortSeconds() > candidate.targetShortSeconds()) {
            throw new IllegalArgumentException(
                    "Script targetShortSeconds cannot exceed the candidate target. candidateKey="
                            + candidate.candidateKey()
                            + ", scriptTarget=" + submission.targetShortSeconds()
                            + ", candidateTarget=" + candidate.targetShortSeconds()
            );
        }

        List<AnimeMomentHookEditorialScriptSubmission.Beat> beats =
                submission.beats() == null ? List.of() : submission.beats();

        if (beats.isEmpty()) {
            throw new IllegalArgumentException(
                    "At least one script beat is required for candidateKey="
                            + candidate.candidateKey()
            );
        }
        if (beats.size() > MAX_BEATS) {
            throw new IllegalArgumentException(
                    "Too many script beats for candidateKey=" + candidate.candidateKey()
            );
        }

        List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors =
                candidate.anchors() == null ? List.of() : candidate.anchors();

        Map<String, Integer> anchorIndexes = new HashMap<>();
        Map<String, AnimeMomentHookEditorialPackageSubmission.Anchor> anchorsByKey =
                new HashMap<>();
        for (int index = 0; index < anchors.size(); index++) {
            AnimeMomentHookEditorialPackageSubmission.Anchor anchor = anchors.get(index);
            anchorIndexes.put(anchor.anchorKey(), index);
            anchorsByKey.put(anchor.anchorKey(), anchor);
        }

        Set<String> compressiblePairs = new HashSet<>();
        List<AnimeMomentHookEditorialPackageSubmission.CompressibleSection> sections =
                candidate.compressibleSections() == null
                        ? List.of()
                        : candidate.compressibleSections();
        for (AnimeMomentHookEditorialPackageSubmission.CompressibleSection section : sections) {
            compressiblePairs.add(
                    pairKey(section.afterAnchorKey(), section.beforeAnchorKey())
            );
        }

        Set<Integer> orders = new HashSet<>();
        Set<String> sourceAudioAnchorKeys = new HashSet<>();
        Set<String> narrationPlacements = new HashSet<>();
        Map<String, Integer> gapNarrationCounts = new HashMap<>();
        int previousLogicalPosition = -1;

        List<AnimeMomentHookEditorialScriptSubmission.Beat> sorted = new ArrayList<>(beats);
        sorted.sort(java.util.Comparator.comparingInt(beat ->
                beat.order() == null ? Integer.MAX_VALUE : beat.order()
        ));

        for (int index = 0; index < sorted.size(); index++) {
            AnimeMomentHookEditorialScriptSubmission.Beat beat = sorted.get(index);
            if (beat == null) {
                throw new IllegalArgumentException(
                        "Script beat cannot be null for candidateKey="
                                + candidate.candidateKey()
                );
            }
            if (beat.order() == null || beat.order() < 0) {
                throw new IllegalArgumentException(
                        "Script beat order must be a non-negative integer for candidateKey="
                                + candidate.candidateKey()
                );
            }
            if (!orders.add(beat.order())) {
                throw new IllegalArgumentException(
                        "Duplicate script beat order=" + beat.order()
                                + " for candidateKey=" + candidate.candidateKey()
                );
            }
            if (beat.order() != index) {
                throw new IllegalArgumentException(
                        "Script beat orders must be contiguous starting at 0 for candidateKey="
                                + candidate.candidateKey()
                );
            }

            String type = requiredText(beat.type(), "script beat type");
            int logicalPosition;

            if (SOURCE_AUDIO.equals(type)) {
                logicalPosition = validateSourceAudioBeat(
                        beat,
                        candidate,
                        anchorIndexes,
                        anchorsByKey,
                        sourceAudioAnchorKeys
                );
            } else if (NARRATION.equals(type)) {
                logicalPosition = validateNarrationBeat(
                        beat,
                        candidate,
                        anchors,
                        anchorIndexes,
                        compressiblePairs,
                        narrationPlacements,
                        gapNarrationCounts
                );
            } else {
                throw new IllegalArgumentException(
                        "Unsupported script beat type='" + type
                                + "'. Supported types are SOURCE_AUDIO and NARRATION"
                );
            }

            if (logicalPosition < previousLogicalPosition) {
                throw new IllegalArgumentException(
                        "Script beats move backward through candidate chronology. candidateKey="
                                + candidate.candidateKey()
                                + ", order=" + beat.order()
                );
            }
            previousLogicalPosition = logicalPosition;
        }

        validateRequiredSourceAudioCoverage(
                candidate,
                anchors,
                sourceAudioAnchorKeys
        );
    }

    private int validateSourceAudioBeat(
            AnimeMomentHookEditorialScriptSubmission.Beat beat,
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate,
            Map<String, Integer> anchorIndexes,
            Map<String, AnimeMomentHookEditorialPackageSubmission.Anchor> anchorsByKey,
            Set<String> sourceAudioAnchorKeys
    ) {
        String anchorKey = requiredMachineKey(beat.anchorKey(), "anchorKey");
        AnimeMomentHookEditorialPackageSubmission.Anchor anchor = anchorsByKey.get(anchorKey);
        if (anchor == null) {
            throw new IllegalArgumentException(
                    "SOURCE_AUDIO beat references unknown anchorKey='" + anchorKey
                            + "' for candidateKey=" + candidate.candidateKey()
            );
        }
        if (!anchor.preserveOriginalAudio()) {
            throw new IllegalArgumentException(
                    "SOURCE_AUDIO beat may only reference an anchor that preserves original audio. candidateKey="
                            + candidate.candidateKey()
                            + ", anchorKey=" + anchorKey
            );
        }
        if (!sourceAudioAnchorKeys.add(anchorKey)) {
            throw new IllegalArgumentException(
                    "Duplicate SOURCE_AUDIO beat for anchorKey='" + anchorKey
                            + "' and candidateKey=" + candidate.candidateKey()
            );
        }

        requireBlank(beat.afterAnchorKey(), "afterAnchorKey", SOURCE_AUDIO);
        requireBlank(beat.beforeAnchorKey(), "beforeAnchorKey", SOURCE_AUDIO);
        requireBlank(beat.narrationText(), "narrationText", SOURCE_AUDIO);
        if (beat.storyPurpose() != null) {
            validateTextLength(beat.storyPurpose(), "storyPurpose");
        }

        return anchorIndexes.get(anchorKey) * 2 + 1;
    }

    private int validateNarrationBeat(
            AnimeMomentHookEditorialScriptSubmission.Beat beat,
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate,
            List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors,
            Map<String, Integer> anchorIndexes,
            Set<String> compressiblePairs,
            Set<String> narrationPlacements,
            Map<String, Integer> gapNarrationCounts
    ) {
        requireBlank(beat.anchorKey(), "anchorKey", NARRATION);
        requiredText(beat.narrationText(), "narrationText");
        validateTextLength(beat.narrationText(), "narrationText");
        requiredText(beat.storyPurpose(), "storyPurpose");
        validateTextLength(beat.storyPurpose(), "storyPurpose");

        String after = normalizeNullableMachineKey(
                beat.afterAnchorKey(),
                "afterAnchorKey"
        );
        String before = normalizeNullableMachineKey(
                beat.beforeAnchorKey(),
                "beforeAnchorKey"
        );

        if (after == null && before == null) {
            throw new IllegalArgumentException(
                    "NARRATION beat must reference its chronological placement using afterAnchorKey and/or beforeAnchorKey. candidateKey="
                            + candidate.candidateKey()
            );
        }

        int logicalPosition;
        String placementKey;

        if (after == null) {
            Integer beforeIndex = anchorIndexes.get(before);
            if (beforeIndex == null || beforeIndex != 0) {
                throw new IllegalArgumentException(
                        "Opening NARRATION must reference the first anchor with beforeAnchorKey. candidateKey="
                                + candidate.candidateKey()
                );
            }
            logicalPosition = 0;
            placementKey = "OPENING->" + before;
        } else if (before == null) {
            Integer afterIndex = anchorIndexes.get(after);
            if (afterIndex == null || afterIndex != anchors.size() - 1) {
                throw new IllegalArgumentException(
                        "Closing NARRATION must reference the final anchor with afterAnchorKey. candidateKey="
                                + candidate.candidateKey()
                );
            }
            logicalPosition = anchors.size() * 2;
            placementKey = after + "->CLOSING";
        } else {
            Integer afterIndex = anchorIndexes.get(after);
            Integer beforeIndex = anchorIndexes.get(before);
            if (afterIndex == null || beforeIndex == null) {
                throw new IllegalArgumentException(
                        "NARRATION references an unknown anchor. candidateKey="
                                + candidate.candidateKey()
                );
            }
            if (beforeIndex != afterIndex + 1) {
                throw new IllegalArgumentException(
                        "NARRATION between anchors must reference adjacent anchors. candidateKey="
                                + candidate.candidateKey()
                );
            }

            String pair = pairKey(after, before);
            if (!compressiblePairs.contains(pair)) {
                throw new IllegalArgumentException(
                        "NARRATION between anchors is only allowed in a GPT-declared compressible section. candidateKey="
                                + candidate.candidateKey()
                                + ", after=" + after
                                + ", before=" + before
                );
            }

            logicalPosition = afterIndex * 2 + 2;
            placementKey = pair;
        }

        if (after != null && before != null) {
            // Multiple distinct, ordered narration beats can compress one declared gap.
            // Keep the existing chronological-position check and bound scene proliferation.
            int gapBeatCount = gapNarrationCounts.merge(placementKey, 1, Integer::sum);
            if (gapBeatCount > MAX_NARRATION_BEATS_PER_GAP) {
                throw new IllegalArgumentException(
                        "Too many NARRATION beats in one compressible gap. candidateKey="
                                + candidate.candidateKey()
                                + ", placement=" + placementKey
                );
            }
        } else if (!narrationPlacements.add(placementKey)) {
            throw new IllegalArgumentException(
                    "Only one opening or closing NARRATION beat is allowed. candidateKey="
                            + candidate.candidateKey()
                            + ", placement=" + placementKey
            );
        }

        return logicalPosition;
    }

    private void validateRequiredSourceAudioCoverage(
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate,
            List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors,
            Set<String> sourceAudioAnchorKeys
    ) {
        Set<String> protectedKeys = candidate.protectedAnchorKeys() == null
                ? Set.of()
                : Set.copyOf(candidate.protectedAnchorKeys());

        for (AnimeMomentHookEditorialPackageSubmission.Anchor anchor : anchors) {
            boolean requiredSourceAudio = anchor.mustExperience()
                    || protectedKeys.contains(anchor.anchorKey());

            if (requiredSourceAudio && !anchor.preserveOriginalAudio()) {
                throw new IllegalStateException(
                        "Current editorial candidate is internally inconsistent: protected/mustExperience anchor does not preserve original audio. candidateKey="
                                + candidate.candidateKey()
                                + ", anchorKey=" + anchor.anchorKey()
                );
            }

            if (requiredSourceAudio
                    && !sourceAudioAnchorKeys.contains(anchor.anchorKey())) {
                throw new IllegalArgumentException(
                        "Every protected/mustExperience anchor must appear as SOURCE_AUDIO in the script. candidateKey="
                                + candidate.candidateKey()
                                + ", missingAnchorKey=" + anchor.anchorKey()
                );
            }
        }
    }

    private AnimeMomentHookEditorialPackageSubmission.Candidate findCandidate(
            AnimeMomentHookEditorialPackageResponse editorialPackage,
            String candidateKey
    ) {
        return editorialPackage.candidates().stream()
                .filter(candidate -> candidateKey.equals(candidate.candidateKey()))
                .findFirst()
                .orElseThrow(() -> new ResourceNotFoundException(
                        "No current Moment Hook editorial candidate exists for candidateKey="
                                + candidateKey
                ));
    }

    private String serialize(AnimeMomentHookEditorialScriptSubmission submission) {
        try {
            return objectMapper.writeValueAsString(submission);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to serialize Moment Hook editorial script",
                    exception
            );
        }
    }

    private AnimeMomentHookEditorialScriptSubmission deserialize(String json) {
        try {
            return objectMapper.readValue(
                    json,
                    AnimeMomentHookEditorialScriptSubmission.class
            );
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to deserialize Moment Hook editorial script",
                    exception
            );
        }
    }

    private AnimeMomentHookEditorialScriptResponse toResponse(
            AnimeMomentHookEditorialScript entity,
            AnimeMomentHookEditorialScriptSubmission script
    ) {
        return new AnimeMomentHookEditorialScriptResponse(
                entity.getSourceContentId(),
                entity.getSourceFingerprint(),
                entity.getContextFingerprint(),
                entity.getCandidateKey(),
                entity.getEditorialPackageVersion(),
                entity.getScriptVersion(),
                entity.getModel(),
                entity.getTargetShortSeconds(),
                script,
                entity.getCreatedAt(),
                entity.getUpdatedAt()
        );
    }

    private String editorialModel() {
        String configured = intelligenceProperties.externalModel();
        if (configured == null || configured.isBlank()) {
            return "external-editorial";
        }
        return configured.trim();
    }

    private void requireExact(
            String actual,
            String expected,
            String field
    ) {
        if (actual == null || !actual.equals(expected)) {
            throw new IllegalArgumentException(
                    field + " does not match the current editorial context"
            );
        }
    }

    private String requiredMachineKey(String value, String field) {
        String text = requiredText(value, field);
        if (!MACHINE_KEY_PATTERN.matcher(text).matches()) {
            throw new IllegalArgumentException(
                    field + " must match " + MACHINE_KEY_PATTERN.pattern()
            );
        }
        return text;
    }

    private String normalizeNullableMachineKey(String value, String field) {
        if (value == null || value.isBlank()) {
            return null;
        }
        return requiredMachineKey(value, field);
    }

    private String requiredText(String value, String field) {
        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException(field + " is required");
        }
        String normalized = value.trim();
        validateTextLength(normalized, field);
        return normalized;
    }

    private void validateTextLength(String value, String field) {
        if (value.length() > MAX_TEXT_LENGTH) {
            throw new IllegalArgumentException(
                    field + " exceeds maximum length of " + MAX_TEXT_LENGTH
            );
        }
    }

    private void requireBlank(String value, String field, String beatType) {
        if (value != null && !value.isBlank()) {
            throw new IllegalArgumentException(
                    field + " must be blank for " + beatType + " beats"
            );
        }
    }

    private String pairKey(String afterAnchorKey, String beforeAnchorKey) {
        return afterAnchorKey + "->" + beforeAnchorKey;
    }
}
