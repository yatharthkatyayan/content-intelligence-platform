package com.yatharth.contentplatform.content.anime.moment.creative.editorial;

import com.yatharth.contentplatform.content.anime.moment.AnimeMomentHookCandidateDefinition;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterialization;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptSubmission;
import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

/**
 * Deterministically converts the persisted external editorial script into an
 * authoritative creative chronology.
 *
 * This class does not choose exact final clips. SOURCE_AUDIO units expose the
 * GPT-selected anchor region that must contribute original source audio.
 * NARRATION units expose the chronological video region Java may use beneath
 * the authored narration. A later Creative Director phase can choose the best
 * exact subclips inside these regions without changing story order.
 */
public class AnimeMomentHookEditorialCreativeTimelineMaterializer {

    private static final String SOURCE_AUDIO = "SOURCE_AUDIO";
    private static final String NARRATION = "NARRATION";

    private static final String SOURCE_AUDIO_REGION = "SOURCE_AUDIO_REGION";
    private static final String NARRATION_REGION = "NARRATION_REGION";

    private static final String PLAY_SOURCE = "PLAY_SOURCE";
    private static final String NARRATION_OVER_SOURCE = "NARRATION_OVER_SOURCE";
    private static final String STATIC_NARRATION = "NARRATION";

    private static final double MINIMUM_MOVING_REGION_SECONDS = 0.50;
    private static final double NATURAL_NARRATION_WORDS_PER_SECOND = 2.5;
    private static final double EPSILON_SECONDS = 0.001;

    public AnimeMomentHookEditorialCreativeTimeline materialize(
            AnimeMomentHookCandidateDefinition definition,
            AnimeMomentHookEditorialScriptMaterialization scriptMaterialization,
            List<SourceSegment> episodeSegments
    ) {
        if (definition == null || !definition.externalEditorial()) {
            throw new IllegalArgumentException(
                    "External editorial candidate definition is required"
            );
        }
        if (scriptMaterialization == null
                || scriptMaterialization.editorialScript() == null) {
            throw new IllegalArgumentException(
                    "External editorial script materialization is required"
            );
        }

        requireExact(
                scriptMaterialization.candidateKey(),
                definition.candidateKey(),
                "candidateKey"
        );
        requireExact(
                scriptMaterialization.sourceFingerprint(),
                definition.sourceFingerprint(),
                "sourceFingerprint"
        );
        requireExact(
                scriptMaterialization.contextFingerprint(),
                definition.contextFingerprint(),
                "contextFingerprint"
        );
        requireExact(
                scriptMaterialization.model(),
                definition.model(),
                "model"
        );

        AnimeMomentHookEditorialPackageSubmission.Candidate candidate =
                definition.editorialCandidate();

        AnimeMomentHookEditorialScriptSubmission editorialScript =
                scriptMaterialization.editorialScript();

        if (!Objects.equals(
                editorialScript.candidateKey(),
                candidate.candidateKey()
        )) {
            throw new IllegalStateException(
                    "Editorial script candidateKey does not match editorial candidate"
            );
        }

        Map<String, AnimeMomentHookEditorialPackageSubmission.Anchor> anchorsByKey =
                new HashMap<>();

        for (AnimeMomentHookEditorialPackageSubmission.Anchor anchor :
                safeAnchors(candidate)) {
            if (anchor == null || isBlank(anchor.anchorKey())) {
                throw new IllegalStateException(
                        "Editorial candidate contains an invalid anchor"
                );
            }
            anchorsByKey.put(anchor.anchorKey(), anchor);
        }

        List<AnimeMomentHookEditorialScriptSubmission.Beat> orderedBeats =
                new ArrayList<>(
                        editorialScript.beats() == null
                                ? List.of()
                                : editorialScript.beats()
                );
        orderedBeats.sort(
                Comparator.comparingInt(beat ->
                        beat == null || beat.order() == null
                                ? Integer.MAX_VALUE
                                : beat.order()
                )
        );

        Set<String> sourceAudioAnchorKeys = new HashSet<>();
        for (AnimeMomentHookEditorialScriptSubmission.Beat beat : orderedBeats) {
            if (beat != null && SOURCE_AUDIO.equals(beat.type())) {
                sourceAudioAnchorKeys.add(beat.anchorKey());
            }
        }

        List<SourceSegment> safeSegments = episodeSegments == null
                ? List.of()
                : episodeSegments.stream()
                .filter(Objects::nonNull)
                .filter(segment -> segment.getId() != null)
                .filter(segment -> segment.getStartTimeSeconds() != null)
                .filter(segment -> segment.getEndTimeSeconds() != null)
                .sorted(Comparator.comparing(SourceSegment::getStartTimeSeconds))
                .toList();

        List<AnimeMomentHookEditorialCreativeTimeline.Unit> units =
                new ArrayList<>();

        for (int index = 0; index < orderedBeats.size(); index++) {
            AnimeMomentHookEditorialScriptSubmission.Beat beat =
                    orderedBeats.get(index);

            if (beat == null || beat.order() == null) {
                throw new IllegalStateException(
                        "Editorial script contains an invalid beat"
                );
            }

            if (SOURCE_AUDIO.equals(beat.type())) {
                units.add(
                        sourceAudioUnit(
                                beat,
                                anchorsByKey,
                                candidate,
                                safeSegments
                        )
                );
                continue;
            }

            if (NARRATION.equals(beat.type())) {
                units.add(
                        narrationUnit(
                                beat,
                                anchorsByKey,
                                sourceAudioAnchorKeys,
                                candidate,
                                safeSegments
                        )
                );
                continue;
            }

            throw new IllegalStateException(
                    "Unsupported editorial script beat type=" + beat.type()
            );
        }

        validateChronology(units, candidate);

        return new AnimeMomentHookEditorialCreativeTimeline(
                definition.sourceOrder(),
                definition.candidateKey(),
                definition.sourceFingerprint(),
                definition.contextFingerprint(),
                scriptMaterialization.editorialPackageVersion(),
                scriptMaterialization.scriptVersion(),
                definition.model(),
                scriptMaterialization.targetShortSeconds(),
                candidate.storyStartSeconds(),
                candidate.storyEndSeconds(),
                List.copyOf(units)
        );
    }

    private AnimeMomentHookEditorialCreativeTimeline.Unit sourceAudioUnit(
            AnimeMomentHookEditorialScriptSubmission.Beat beat,
            Map<String, AnimeMomentHookEditorialPackageSubmission.Anchor> anchorsByKey,
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate,
            List<SourceSegment> episodeSegments
    ) {
        AnimeMomentHookEditorialPackageSubmission.Anchor anchor =
                anchorsByKey.get(beat.anchorKey());

        if (anchor == null) {
            throw new IllegalStateException(
                    "SOURCE_AUDIO beat references unknown anchorKey="
                            + beat.anchorKey()
            );
        }
        if (!anchor.preserveOriginalAudio()) {
            throw new IllegalStateException(
                    "SOURCE_AUDIO anchor must preserve original audio. anchorKey="
                            + anchor.anchorKey()
            );
        }

        double start = clamp(
                anchor.startTimeSeconds(),
                candidate.storyStartSeconds(),
                candidate.storyEndSeconds()
        );
        double end = clamp(
                anchor.endTimeSeconds(),
                candidate.storyStartSeconds(),
                candidate.storyEndSeconds()
        );

        requireUsableRange(start, end, "SOURCE_AUDIO", anchor.anchorKey());

        return new AnimeMomentHookEditorialCreativeTimeline.Unit(
                beat.order(),
                SOURCE_AUDIO_REGION,
                PLAY_SOURCE,
                null,
                anchor.anchorKey(),
                null,
                null,
                start,
                end,
                round3(end - start),
                true,
                null,
                false,
                segmentIdsForRange(episodeSegments, start, end),
                "EXACT_GPT_ANCHOR_REGION",
                "SELECT_STRONGEST_SUBCLIP_WITHIN_REGION_PRESERVE_SOURCE_AUDIO",
                null,
                beat.storyPurpose(),
                anchor.role(),
                anchor.importance(),
                anchor.preserveOriginalAudio(),
                anchor.mustExperience()
        );
    }

    private AnimeMomentHookEditorialCreativeTimeline.Unit narrationUnit(
            AnimeMomentHookEditorialScriptSubmission.Beat beat,
            Map<String, AnimeMomentHookEditorialPackageSubmission.Anchor> anchorsByKey,
            Set<String> sourceAudioAnchorKeys,
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate,
            List<SourceSegment> episodeSegments
    ) {
        AnimeMomentHookEditorialPackageSubmission.Anchor after =
                isBlank(beat.afterAnchorKey())
                        ? null
                        : anchorsByKey.get(beat.afterAnchorKey());

        AnimeMomentHookEditorialPackageSubmission.Anchor before =
                isBlank(beat.beforeAnchorKey())
                        ? null
                        : anchorsByKey.get(beat.beforeAnchorKey());

        if (!isBlank(beat.afterAnchorKey()) && after == null) {
            throw new IllegalStateException(
                    "NARRATION beat references unknown afterAnchorKey="
                            + beat.afterAnchorKey()
            );
        }
        if (!isBlank(beat.beforeAnchorKey()) && before == null) {
            throw new IllegalStateException(
                    "NARRATION beat references unknown beforeAnchorKey="
                            + beat.beforeAnchorKey()
            );
        }

        double start;
        double end;
        String resolution;

        if (after == null && before != null) {
            start = candidate.storyStartSeconds();

            if (sourceAudioAnchorKeys.contains(before.anchorKey())) {
                end = before.startTimeSeconds();
                resolution = "OPENING_STORY_GAP_BEFORE_SOURCE_AUDIO";
            } else {
                end = before.endTimeSeconds();
                resolution = "OPENING_INCLUDES_UNPRESERVED_FIRST_ANCHOR";
            }
        } else if (after != null && before != null) {
            start = after.endTimeSeconds();

            if (sourceAudioAnchorKeys.contains(before.anchorKey())) {
                end = before.startTimeSeconds();
                resolution = "BETWEEN_ADJACENT_ANCHORS";
            } else {
                end = before.endTimeSeconds();
                resolution = "BETWEEN_ANCHORS_INCLUDES_UNPRESERVED_BEFORE_ANCHOR";
            }
        } else if (after != null) {
            start = after.endTimeSeconds();
            end = candidate.storyEndSeconds();
            resolution = "CLOSING_STORY_GAP_AFTER_FINAL_ANCHOR";
        } else {
            throw new IllegalStateException(
                    "NARRATION beat does not define chronological placement"
            );
        }

        start = clamp(
                start,
                candidate.storyStartSeconds(),
                candidate.storyEndSeconds()
        );
        end = clamp(
                end,
                candidate.storyStartSeconds(),
                candidate.storyEndSeconds()
        );

        if (end + EPSILON_SECONDS < start) {
            throw new IllegalStateException(
                    "Resolved narration region moves backward. candidateKey="
                            + candidate.candidateKey()
                            + ", order=" + beat.order()
                            + ", range=" + start + ".." + end
            );
        }

        if (end < start) {
            end = start;
        }

        double availableSeconds = Math.max(0.0, end - start);
        boolean movingWindowAvailable =
                availableSeconds + EPSILON_SECONDS
                        >= MINIMUM_MOVING_REGION_SECONDS;

        int estimatedNarrationSeconds =
                estimateNarrationSeconds(beat.narrationText());

        boolean movingWindowFitsNarration =
                movingWindowAvailable
                        && availableSeconds + EPSILON_SECONDS
                        >= estimatedNarrationSeconds;

        if (!movingWindowAvailable) {
            resolution += "_STATIC_FALLBACK_REQUIRED";
        } else if (!movingWindowFitsNarration) {
            resolution += "_MOVING_WINDOW_TOO_SHORT_FOR_NARRATION";
        }

        String selectionPolicy = movingWindowFitsNarration
                ? "USE_MOVING_FOOTAGE_WITHIN_REGION"
                : "USE_STATIC_FRAME_FALLBACK_WITHIN_OR_AT_REGION_BOUNDARY";

        return new AnimeMomentHookEditorialCreativeTimeline.Unit(
                beat.order(),
                NARRATION_REGION,
                NARRATION_OVER_SOURCE,
                STATIC_NARRATION,
                null,
                beat.afterAnchorKey(),
                beat.beforeAnchorKey(),
                start,
                end,
                round3(availableSeconds),
                movingWindowAvailable,
                estimatedNarrationSeconds,
                movingWindowFitsNarration,
                segmentIdsForRange(episodeSegments, start, end),
                resolution,
                selectionPolicy,
                beat.narrationText(),
                beat.storyPurpose(),
                null,
                null,
                false,
                false
        );
    }

    private void validateChronology(
            List<AnimeMomentHookEditorialCreativeTimeline.Unit> units,
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate
    ) {
        double previousStart = candidate.storyStartSeconds();
        int expectedOrder = 0;

        for (AnimeMomentHookEditorialCreativeTimeline.Unit unit : units) {
            if (unit.order() != expectedOrder) {
                throw new IllegalStateException(
                        "Editorial creative timeline orders must be contiguous. candidateKey="
                                + candidate.candidateKey()
                );
            }

            if (unit.sourceStartTimeSeconds() + EPSILON_SECONDS
                    < previousStart) {
                throw new IllegalStateException(
                        "Editorial creative timeline moves backward. candidateKey="
                                + candidate.candidateKey()
                                + ", order=" + unit.order()
                );
            }

            previousStart = unit.sourceStartTimeSeconds();
            expectedOrder++;
        }
    }

    private int estimateNarrationSeconds(String text) {
        if (isBlank(text)) {
            return 0;
        }

        int words = text.trim().split("\\s+").length;

        return Math.max(
                1,
                (int) Math.ceil(
                        words / NATURAL_NARRATION_WORDS_PER_SECOND
                )
        );
    }

    private List<Long> segmentIdsForRange(
            List<SourceSegment> episodeSegments,
            double start,
            double end
    ) {
        if (end - start < EPSILON_SECONDS) {
            return List.of();
        }

        return episodeSegments.stream()
                .filter(segment ->
                        segment.getStartTimeSeconds() < end
                                && segment.getEndTimeSeconds() > start
                )
                .map(SourceSegment::getId)
                .distinct()
                .toList();
    }

    private List<AnimeMomentHookEditorialPackageSubmission.Anchor> safeAnchors(
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate
    ) {
        if (candidate == null
                || candidate.anchors() == null
                || candidate.anchors().isEmpty()) {
            throw new IllegalStateException(
                    "External editorial candidate requires anchors"
            );
        }
        return candidate.anchors();
    }

    private void requireUsableRange(
            double start,
            double end,
            String type,
            String key
    ) {
        if (end - start < EPSILON_SECONDS) {
            throw new IllegalStateException(
                    type + " region must have positive duration. key=" + key
            );
        }
    }

    private double clamp(
            double value,
            double minimum,
            double maximum
    ) {
        return Math.max(minimum, Math.min(maximum, value));
    }

    private double round3(double value) {
        return Math.round(value * 1000.0) / 1000.0;
    }

    private void requireExact(
            String actual,
            String expected,
            String fieldName
    ) {
        if (!Objects.equals(actual, expected)) {
            throw new IllegalStateException(
                    "Editorial creative timeline "
                            + fieldName
                            + " mismatch. expected="
                            + expected
                            + ", actual=" + actual
            );
        }
    }

    private boolean isBlank(String value) {
        return value == null || value.isBlank();
    }
}
