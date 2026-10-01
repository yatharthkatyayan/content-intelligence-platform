package com.yatharth.contentplatform.content.anime.moment.editorial;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextResponse;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextService;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeMomentHookEditorialPackageService {

    public static final String PACKAGE_VERSION = "anime-moment-hook-editorial-v1";
    private static final int MAX_CANDIDATES = 12;
    private static final int MAX_ANCHORS_PER_CANDIDATE = 40;
    private static final int MAX_TARGET_SHORT_SECONDS = 180;
    private static final Pattern MACHINE_KEY_PATTERN = Pattern.compile(
            "[a-z0-9][a-z0-9._-]{0,119}"
    );

    private static final Set<String> ALLOWED_ANCHOR_ROLES = Set.of(
            "SETUP",
            "REVEAL",
            "REACTION",
            "ACTION",
            "REVERSAL",
            "PAYOFF",
            "EXPLANATION",
            "CLIFFHANGER"
    );

    private static final Set<String> ALLOWED_IMPORTANCE = Set.of(
            "REQUIRED",
            "SUPPORTING",
            "OPTIONAL"
    );

    private final AnimeMomentHookEditorialPackageRepository packageRepository;
    private final AnimeEpisodeEditorialContextService editorialContextService;
    private final AnimeEpisodeIntelligenceRepository intelligenceRepository;
    private final AnimeEpisodeIntelligenceProperties intelligenceProperties;
    private final ObjectMapper objectMapper;

    @Transactional
    public AnimeMomentHookEditorialPackageResponse submit(
            Long sourceContentId,
            AnimeMomentHookEditorialPackageSubmission submission
    ) {
        if (submission == null) {
            throw new IllegalArgumentException(
                    "Moment Hook editorial package submission is required"
            );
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

        ensureEpisodeIntelligenceExists(
                sourceContentId,
                context.sourceFingerprint()
        );

        List<AnimeMomentHookEditorialPackageSubmission.Candidate> candidates =
                submission.candidates() == null
                        ? List.of()
                        : submission.candidates();

        validateCandidates(
                candidates,
                context.episodeDurationSeconds()
        );

        String model = editorialModel();

        AnimeMomentHookEditorialPackage entity = packageRepository
                .findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndPackageVersionAndModel(
                        sourceContentId,
                        context.sourceFingerprint(),
                        context.contextFingerprint(),
                        PACKAGE_VERSION,
                        model
                )
                .orElseGet(AnimeMomentHookEditorialPackage::new);

        entity.setSourceContentId(sourceContentId);
        entity.setSourceFingerprint(context.sourceFingerprint());
        entity.setContextFingerprint(context.contextFingerprint());
        entity.setPackageVersion(PACKAGE_VERSION);
        entity.setModel(model);
        entity.setCandidateCount(candidates.size());
        entity.setPackageJson(serializeCandidates(candidates));

        AnimeMomentHookEditorialPackage saved = packageRepository.saveAndFlush(entity);

        log.info(
                "[ANIME-EDITORIAL] Accepted Moment Hook candidate/story package. sourceContentId={}, contextFingerprint={}, model={}, candidates={}",
                sourceContentId,
                context.contextFingerprint(),
                model,
                candidates.size()
        );

        return toResponse(saved, candidates);
    }

    @Transactional(readOnly = true)
    public AnimeMomentHookEditorialPackageResponse getCurrent(
            Long sourceContentId
    ) {
        AnimeEpisodeEditorialContextResponse context =
                editorialContextService.get(sourceContentId);

        String model = editorialModel();

        AnimeMomentHookEditorialPackage entity = packageRepository
                .findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndPackageVersionAndModel(
                        sourceContentId,
                        context.sourceFingerprint(),
                        context.contextFingerprint(),
                        PACKAGE_VERSION,
                        model
                )
                .orElseThrow(() -> new ResourceNotFoundException(
                        "No current Moment Hook editorial package exists for sourceContentId="
                                + sourceContentId
                ));

        return toResponse(
                entity,
                deserializeCandidates(entity.getPackageJson())
        );
    }

    private void ensureEpisodeIntelligenceExists(
            Long sourceContentId,
            String sourceFingerprint
    ) {
        if (intelligenceRepository
                .findTopBySourceContentIdAndSourceFingerprintOrderByCreatedAtDesc(
                        sourceContentId,
                        sourceFingerprint
                )
                .isEmpty()) {
            throw new IllegalStateException(
                    "Current Episode Intelligence is required before submitting Moment Hook candidates"
            );
        }
    }

    private void validateCandidates(
            List<AnimeMomentHookEditorialPackageSubmission.Candidate> candidates,
            double episodeDurationSeconds
    ) {
        if (candidates.isEmpty()) {
            throw new IllegalArgumentException(
                    "At least one Moment Hook candidate is required"
            );
        }
        if (candidates.size() > MAX_CANDIDATES) {
            throw new IllegalArgumentException(
                    "Moment Hook candidate package exceeds maximum candidate count: "
                            + MAX_CANDIDATES
            );
        }

        Set<String> candidateKeys = new HashSet<>();

        for (AnimeMomentHookEditorialPackageSubmission.Candidate candidate : candidates) {
            validateCandidate(
                    candidate,
                    episodeDurationSeconds,
                    candidateKeys
            );
        }
    }

    private void validateCandidate(
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate,
            double episodeDurationSeconds,
            Set<String> candidateKeys
    ) {
        if (candidate == null) {
            throw new IllegalArgumentException(
                    "Moment Hook candidate cannot be null"
            );
        }

        String candidateKey = requiredText(
                candidate.candidateKey(),
                "candidateKey"
        );
        validateMachineKey(candidateKey, "candidateKey");
        if (!candidateKeys.add(candidateKey)) {
            throw new IllegalArgumentException(
                    "Duplicate Moment Hook candidateKey: " + candidateKey
            );
        }

        requiredText(candidate.title(), "candidate title");
        requiredText(candidate.hook(), "candidate hook");
        requiredText(candidate.storySummary(), "candidate storySummary");
        requiredText(candidate.editorialAngle(), "candidate editorialAngle");
        requiredText(candidate.whyThisWorks(), "candidate whyThisWorks");

        validateRange(
                candidate.storyStartSeconds(),
                candidate.storyEndSeconds(),
                episodeDurationSeconds,
                "candidate story range"
        );

        if (candidate.targetShortSeconds() == null
                || candidate.targetShortSeconds() <= 0
                || candidate.targetShortSeconds() > MAX_TARGET_SHORT_SECONDS) {
            throw new IllegalArgumentException(
                    "candidate targetShortSeconds must be between 1 and "
                            + MAX_TARGET_SHORT_SECONDS
                            + " for candidateKey=" + candidateKey
            );
        }

        List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors =
                candidate.anchors() == null
                        ? List.of()
                        : candidate.anchors();

        if (anchors.isEmpty()) {
            throw new IllegalArgumentException(
                    "At least one source anchor is required for candidateKey="
                            + candidateKey
            );
        }
        if (anchors.size() > MAX_ANCHORS_PER_CANDIDATE) {
            throw new IllegalArgumentException(
                    "Too many source anchors for candidateKey=" + candidateKey
            );
        }

        Map<String, Integer> anchorIndexes = validateAnchors(
                candidate,
                anchors,
                episodeDurationSeconds
        );

        validateCompressibleSections(
                candidate,
                anchors,
                anchorIndexes
        );

        validateProtectedAnchors(
                candidate,
                anchors,
                anchorIndexes
        );
    }

    private Map<String, Integer> validateAnchors(
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate,
            List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors,
            double episodeDurationSeconds
    ) {
        Map<String, Integer> indexes = new HashMap<>();
        double previousEnd = -1.0;

        for (int index = 0; index < anchors.size(); index++) {
            AnimeMomentHookEditorialPackageSubmission.Anchor anchor = anchors.get(index);
            if (anchor == null) {
                throw new IllegalArgumentException(
                        "Source anchor cannot be null for candidateKey="
                                + candidate.candidateKey()
                );
            }

            String anchorKey = requiredText(
                    anchor.anchorKey(),
                    "anchorKey"
            );
            validateMachineKey(anchorKey, "anchorKey");
            if (indexes.put(anchorKey, index) != null) {
                throw new IllegalArgumentException(
                        "Duplicate anchorKey='" + anchorKey
                                + "' for candidateKey=" + candidate.candidateKey()
                );
            }

            String role = requiredText(anchor.role(), "anchor role");
            if (!ALLOWED_ANCHOR_ROLES.contains(role)) {
                throw new IllegalArgumentException(
                        "Unsupported anchor role='" + anchor.role()
                                + "' for candidateKey=" + candidate.candidateKey()
                );
            }

            String importance = requiredText(
                    anchor.importance(),
                    "anchor importance"
            );
            if (!ALLOWED_IMPORTANCE.contains(importance)) {
                throw new IllegalArgumentException(
                        "Unsupported anchor importance='" + anchor.importance()
                                + "' for candidateKey=" + candidate.candidateKey()
                );
            }

            requiredText(anchor.description(), "anchor description");

            validateRange(
                    anchor.startTimeSeconds(),
                    anchor.endTimeSeconds(),
                    episodeDurationSeconds,
                    "source anchor"
            );

            if (anchor.startTimeSeconds() < candidate.storyStartSeconds()
                    || anchor.endTimeSeconds() > candidate.storyEndSeconds()) {
                throw new IllegalArgumentException(
                        "Source anchor falls outside candidate story range. candidateKey="
                                + candidate.candidateKey()
                                + ", anchorKey=" + anchorKey
                );
            }

            if (index > 0 && anchor.startTimeSeconds() < previousEnd) {
                throw new IllegalArgumentException(
                        "Source anchors must be chronological and non-overlapping. candidateKey="
                                + candidate.candidateKey()
                                + ", anchorKey=" + anchorKey
                );
            }

            if (anchor.mustExperience() && !anchor.preserveOriginalAudio()) {
                throw new IllegalArgumentException(
                        "mustExperience source anchors must preserve original audio. candidateKey="
                                + candidate.candidateKey()
                                + ", anchorKey=" + anchorKey
                );
            }

            previousEnd = anchor.endTimeSeconds();
        }

        return indexes;
    }

    private void validateCompressibleSections(
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate,
            List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors,
            Map<String, Integer> anchorIndexes
    ) {
        List<AnimeMomentHookEditorialPackageSubmission.CompressibleSection> sections =
                candidate.compressibleSections() == null
                        ? List.of()
                        : candidate.compressibleSections();

        Set<String> pairs = new HashSet<>();

        for (AnimeMomentHookEditorialPackageSubmission.CompressibleSection section : sections) {
            if (section == null) {
                throw new IllegalArgumentException(
                        "Compressible section cannot be null for candidateKey="
                                + candidate.candidateKey()
                );
            }

            String after = requiredText(
                    section.afterAnchorKey(),
                    "compressible afterAnchorKey"
            );
            String before = requiredText(
                    section.beforeAnchorKey(),
                    "compressible beforeAnchorKey"
            );
            requiredText(section.storyPurpose(), "compressible storyPurpose");

            Integer afterIndex = anchorIndexes.get(after);
            Integer beforeIndex = anchorIndexes.get(before);

            if (afterIndex == null || beforeIndex == null) {
                throw new IllegalArgumentException(
                        "Compressible section references an unknown anchor. candidateKey="
                                + candidate.candidateKey()
                );
            }
            if (beforeIndex != afterIndex + 1) {
                throw new IllegalArgumentException(
                        "Compressible sections must reference adjacent source anchors. candidateKey="
                                + candidate.candidateKey()
                                + ", after=" + after
                                + ", before=" + before
                );
            }

            AnimeMomentHookEditorialPackageSubmission.Anchor afterAnchor =
                    anchors.get(afterIndex);
            AnimeMomentHookEditorialPackageSubmission.Anchor beforeAnchor =
                    anchors.get(beforeIndex);

            if (beforeAnchor.startTimeSeconds() <= afterAnchor.endTimeSeconds()) {
                throw new IllegalArgumentException(
                        "Compressible section does not contain an actual chronological gap. candidateKey="
                                + candidate.candidateKey()
                                + ", after=" + after
                                + ", before=" + before
                );
            }

            String pair = after + "->" + before;
            if (!pairs.add(pair)) {
                throw new IllegalArgumentException(
                        "Duplicate compressible section for candidateKey="
                                + candidate.candidateKey()
                                + ": " + pair
                );
            }
        }
    }

    private void validateProtectedAnchors(
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate,
            List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors,
            Map<String, Integer> anchorIndexes
    ) {
        List<String> protectedKeys = candidate.protectedAnchorKeys() == null
                ? List.of()
                : candidate.protectedAnchorKeys();

        Set<String> uniqueProtectedKeys = new HashSet<>();
        for (String protectedKeyValue : protectedKeys) {
            String protectedKey = requiredText(
                    protectedKeyValue,
                    "protectedAnchorKey"
            );
            if (!anchorIndexes.containsKey(protectedKey)) {
                throw new IllegalArgumentException(
                        "protectedAnchorKeys contains an unknown anchor. candidateKey="
                                + candidate.candidateKey()
                                + ", anchorKey=" + protectedKey
                );
            }
            if (!uniqueProtectedKeys.add(protectedKey)) {
                throw new IllegalArgumentException(
                        "Duplicate protectedAnchorKey for candidateKey="
                                + candidate.candidateKey()
                                + ": " + protectedKey
                );
            }
        }

        for (AnimeMomentHookEditorialPackageSubmission.Anchor anchor : anchors) {
            if (anchor.mustExperience()
                    && !uniqueProtectedKeys.contains(anchor.anchorKey())) {
                throw new IllegalArgumentException(
                        "Every mustExperience anchor must be listed in protectedAnchorKeys. candidateKey="
                                + candidate.candidateKey()
                                + ", anchorKey=" + anchor.anchorKey()
                );
            }
        }
    }

    private void validateRange(
            double start,
            double end,
            double episodeDurationSeconds,
            String label
    ) {
        if (!Double.isFinite(start)
                || !Double.isFinite(end)
                || start < 0.0
                || end <= start
                || end > episodeDurationSeconds + 0.5) {
            throw new IllegalArgumentException(
                    label + " is outside the current episode timeline"
            );
        }
    }

    private String editorialModel() {
        String model = trimToNull(intelligenceProperties.externalModel());
        return model == null ? "external-editorial" : model;
    }

    private String serializeCandidates(
            List<AnimeMomentHookEditorialPackageSubmission.Candidate> candidates
    ) {
        try {
            return objectMapper.writeValueAsString(candidates);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to serialize Moment Hook editorial candidates",
                    exception
            );
        }
    }

    private List<AnimeMomentHookEditorialPackageSubmission.Candidate> deserializeCandidates(
            String json
    ) {
        try {
            return objectMapper.readValue(
                    json,
                    objectMapper.getTypeFactory().constructCollectionType(
                            List.class,
                            AnimeMomentHookEditorialPackageSubmission.Candidate.class
                    )
            );
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to deserialize persisted Moment Hook editorial candidates",
                    exception
            );
        }
    }

    private AnimeMomentHookEditorialPackageResponse toResponse(
            AnimeMomentHookEditorialPackage entity,
            List<AnimeMomentHookEditorialPackageSubmission.Candidate> candidates
    ) {
        return new AnimeMomentHookEditorialPackageResponse(
                entity.getSourceContentId(),
                entity.getSourceFingerprint(),
                entity.getContextFingerprint(),
                entity.getPackageVersion(),
                entity.getModel(),
                entity.getCandidateCount(),
                List.copyOf(candidates),
                entity.getCreatedAt(),
                entity.getUpdatedAt()
        );
    }

    private void requireExact(
            String submitted,
            String authoritative,
            String fieldName
    ) {
        if (submitted == null || submitted.isBlank()) {
            throw new IllegalArgumentException(
                    fieldName + " is required"
            );
        }
        if (!submitted.equals(authoritative)) {
            throw new IllegalArgumentException(
                    fieldName + " does not match the current editorial context"
            );
        }
    }

    private void validateMachineKey(
            String value,
            String fieldName
    ) {
        if (!MACHINE_KEY_PATTERN.matcher(value).matches()) {
            throw new IllegalArgumentException(
                    fieldName
                            + " must use lowercase letters, numbers, '.', '_' or '-' only: "
                            + value
            );
        }
    }

    private String requiredText(
            String value,
            String fieldName
    ) {
        String trimmed = trimToNull(value);
        if (trimmed == null) {
            throw new IllegalArgumentException(
                    fieldName + " is required"
            );
        }
        return trimmed;
    }

    private String trimToNull(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }
}
