package com.yatharth.contentplatform.content.anime.moment.editorial;

import com.yatharth.contentplatform.content.anime.moment.AnimeMomentHookCandidateDefinition;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryBeat;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProvider;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeMomentHookEditorialMaterializer {

    private static final String GAP_TYPE = "COMPRESSIBLE_GAP";
    private static final String ANCHOR_TYPE = "SOURCE_ANCHOR";

    private final AnimeMomentHookEditorialPackageService packageService;
    private final AnimeEpisodeIntelligenceProperties intelligenceProperties;

    public boolean usesExternalEditorial() {
        return intelligenceProperties.providerOrDefault()
                == AnimeEpisodeIntelligenceProvider.EXTERNAL;
    }

    public List<AnimeMomentHookCandidateDefinition> materialize(
            Long sourceContentId,
            List<SourceSegment> episodeSegments
    ) {
        if (!usesExternalEditorial()) {
            throw new IllegalStateException(
                    "External Moment Hook editorial materialization requires EXTERNAL intelligence provider"
            );
        }
        if (sourceContentId == null) {
            throw new IllegalArgumentException("Source content ID is required");
        }

        List<SourceSegment> orderedSegments = normalizeSegments(episodeSegments);
        AnimeMomentHookEditorialPackageResponse editorialPackage =
                packageService.getCurrent(sourceContentId);

        List<AnimeMomentHookCandidateDefinition> materialized = new ArrayList<>();

        for (int index = 0; index < editorialPackage.candidates().size(); index++) {
            AnimeMomentHookEditorialPackageSubmission.Candidate editorialCandidate =
                    editorialPackage.candidates().get(index);

            materialized.add(
                    materializeCandidate(
                            index,
                            editorialCandidate,
                            editorialPackage,
                            orderedSegments
                    )
            );
        }

        if (materialized.isEmpty()) {
            throw new IllegalStateException(
                    "Current external Moment Hook editorial package contains no candidates"
            );
        }

        log.info(
                "[ANIME-EDITORIAL] Materialized external Moment Hook candidates. sourceContentId={}, contextFingerprint={}, model={}, candidates={}",
                sourceContentId,
                editorialPackage.contextFingerprint(),
                editorialPackage.model(),
                materialized.size()
        );

        return List.copyOf(materialized);
    }

    private AnimeMomentHookCandidateDefinition materializeCandidate(
            int sourceOrder,
            AnimeMomentHookEditorialPackageSubmission.Candidate editorialCandidate,
            AnimeMomentHookEditorialPackageResponse editorialPackage,
            List<SourceSegment> episodeSegments
    ) {
        List<SourceSegment> storySegments = segmentsOverlapping(
                episodeSegments,
                editorialCandidate.storyStartSeconds(),
                editorialCandidate.storyEndSeconds()
        );

        if (storySegments.isEmpty()) {
            throw new IllegalStateException(
                    "Editorial candidate story range does not overlap any SourceSegment. candidateKey="
                            + editorialCandidate.candidateKey()
            );
        }

        List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors =
                editorialCandidate.anchors();

        int[] anchorAssignments = assignSegmentsToAnchors(
                storySegments,
                anchors,
                editorialCandidate.candidateKey()
        );

        Map<String, AnimeMomentHookEditorialPackageSubmission.CompressibleSection>
                compressibleByPair = compressibleSectionsByPair(editorialCandidate);

        List<Disposition> dispositions = buildDispositions(
                storySegments,
                anchors,
                anchorAssignments,
                compressibleByPair,
                editorialCandidate
        );

        List<AnimeMomentHookStoryBeat> beats = buildStoryBeats(
                storySegments,
                dispositions,
                anchors,
                editorialCandidate
        );

        Set<Long> anchorSegmentIds = new LinkedHashSet<>();
        for (int index = 0; index < anchorAssignments.length; index++) {
            if (anchorAssignments[index] >= 0) {
                anchorSegmentIds.add(storySegments.get(index).getId());
            }
        }

        if (anchorSegmentIds.isEmpty()) {
            throw new IllegalStateException(
                    "Editorial candidate produced no source-anchor segments. candidateKey="
                            + editorialCandidate.candidateKey()
            );
        }

        CandidateMoment candidateMoment = new CandidateMoment(
                List.copyOf(anchorSegmentIds),
                editorialCandidate.whyThisWorks(),
                editorialCandidate.editorialAngle(),
                null
        );

        AnimeMomentHookStoryPlan storyPlan = new AnimeMomentHookStoryPlan(
                storySegments.getFirst().getId(),
                storySegments.getLast().getId(),
                editorialCandidate.storySummary(),
                beats
        );

        return new AnimeMomentHookCandidateDefinition(
                sourceOrder,
                editorialCandidate.candidateKey(),
                candidateMoment,
                storyPlan,
                editorialCandidate,
                editorialPackage.sourceFingerprint(),
                editorialPackage.contextFingerprint(),
                editorialPackage.model()
        );
    }

    private int[] assignSegmentsToAnchors(
            List<SourceSegment> storySegments,
            List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors,
            String candidateKey
    ) {
        int[] assignments = new int[storySegments.size()];
        java.util.Arrays.fill(assignments, -1);

        for (int segmentIndex = 0; segmentIndex < storySegments.size(); segmentIndex++) {
            SourceSegment segment = storySegments.get(segmentIndex);

            double bestOverlap = 0.0;
            int bestAnchor = -1;

            for (int anchorIndex = 0; anchorIndex < anchors.size(); anchorIndex++) {
                AnimeMomentHookEditorialPackageSubmission.Anchor anchor =
                        anchors.get(anchorIndex);

                double overlap = overlapSeconds(
                        segment,
                        anchor.startTimeSeconds(),
                        anchor.endTimeSeconds()
                );

                if (overlap > bestOverlap) {
                    bestOverlap = overlap;
                    bestAnchor = anchorIndex;
                }
            }

            assignments[segmentIndex] = bestAnchor;
        }

        for (int anchorIndex = 0; anchorIndex < anchors.size(); anchorIndex++) {
            boolean represented = false;
            for (int assignment : assignments) {
                if (assignment == anchorIndex) {
                    represented = true;
                    break;
                }
            }

            if (!represented) {
                throw new IllegalStateException(
                        "Editorial source anchor is finer than the available SourceSegment granularity. "
                                + "candidateKey=" + candidateKey
                                + ", anchorKey=" + anchors.get(anchorIndex).anchorKey()
                );
            }
        }

        return assignments;
    }

    private List<Disposition> buildDispositions(
            List<SourceSegment> storySegments,
            List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors,
            int[] anchorAssignments,
            Map<String, AnimeMomentHookEditorialPackageSubmission.CompressibleSection>
                    compressibleByPair,
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate
    ) {
        List<Disposition> dispositions = new ArrayList<>(storySegments.size());

        for (int index = 0; index < storySegments.size(); index++) {
            int anchorIndex = anchorAssignments[index];
            if (anchorIndex >= 0) {
                dispositions.add(Disposition.anchor(anchorIndex));
                continue;
            }

            Integer previousAnchor = previousAssignedAnchor(anchorAssignments, index);
            Integer nextAnchor = nextAssignedAnchor(anchorAssignments, index);

            if (previousAnchor != null && nextAnchor != null) {
                String pair = pairKey(
                        anchors.get(previousAnchor).anchorKey(),
                        anchors.get(nextAnchor).anchorKey()
                );

                AnimeMomentHookEditorialPackageSubmission.CompressibleSection section =
                        compressibleByPair.get(pair);

                if (section != null) {
                    dispositions.add(Disposition.gap(pair, section.storyPurpose()));
                } else {
                    // No GPT-declared compressible gap: preserve continuity as source.
                    dispositions.add(Disposition.anchor(previousAnchor));
                }
                continue;
            }

            String purpose = previousAnchor == null
                    ? "Compress connective material before the first preserved source anchor."
                    : "Compress connective material after the final preserved source anchor.";

            dispositions.add(
                    Disposition.gap(
                            "boundary-" + candidate.candidateKey(),
                            purpose
                    )
            );
        }

        return List.copyOf(dispositions);
    }

    private List<AnimeMomentHookStoryBeat> buildStoryBeats(
            List<SourceSegment> storySegments,
            List<Disposition> dispositions,
            List<AnimeMomentHookEditorialPackageSubmission.Anchor> anchors,
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate
    ) {
        List<AnimeMomentHookStoryBeat> beats = new ArrayList<>();

        int cursor = 0;
        int order = 0;

        while (cursor < dispositions.size()) {
            Disposition disposition = dispositions.get(cursor);
            int end = cursor;

            while (end + 1 < dispositions.size()
                    && disposition.sameRun(dispositions.get(end + 1))) {
                end++;
            }

            SourceSegment startSegment = storySegments.get(cursor);
            SourceSegment endSegment = storySegments.get(end);

            if (disposition.anchorIndex() != null) {
                AnimeMomentHookEditorialPackageSubmission.Anchor anchor =
                        anchors.get(disposition.anchorIndex());

                beats.add(new AnimeMomentHookStoryBeat(
                        order++,
                        ANCHOR_TYPE,
                        anchor.role(),
                        startSegment.getId(),
                        endSegment.getId(),
                        anchor.description(),
                        anchorIntent(anchor)
                ));
            } else {
                beats.add(new AnimeMomentHookStoryBeat(
                        order++,
                        GAP_TYPE,
                        "CONNECTIVE",
                        startSegment.getId(),
                        endSegment.getId(),
                        disposition.gapPurpose(),
                        "GPT marked this chronology as compressible; bridge it concisely with narration over moving source footage when useful."
                ));
            }

            cursor = end + 1;
        }

        if (beats.isEmpty()) {
            throw new IllegalStateException(
                    "Editorial candidate produced no story beats. candidateKey="
                            + candidate.candidateKey()
            );
        }

        return List.copyOf(beats);
    }

    private String anchorIntent(
            AnimeMomentHookEditorialPackageSubmission.Anchor anchor
    ) {
        return "anchorKey=" + anchor.anchorKey()
                + "; importance=" + anchor.importance()
                + "; preserveOriginalAudio=" + anchor.preserveOriginalAudio()
                + "; mustExperience=" + anchor.mustExperience();
    }

    private Map<String, AnimeMomentHookEditorialPackageSubmission.CompressibleSection>
    compressibleSectionsByPair(
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate
    ) {
        Map<String, AnimeMomentHookEditorialPackageSubmission.CompressibleSection> result =
                new HashMap<>();

        List<AnimeMomentHookEditorialPackageSubmission.CompressibleSection> sections =
                candidate.compressibleSections() == null
                        ? List.of()
                        : candidate.compressibleSections();

        for (AnimeMomentHookEditorialPackageSubmission.CompressibleSection section : sections) {
            result.put(
                    pairKey(section.afterAnchorKey(), section.beforeAnchorKey()),
                    section
            );
        }

        return result;
    }

    private Integer previousAssignedAnchor(
            int[] assignments,
            int fromIndex
    ) {
        for (int index = fromIndex - 1; index >= 0; index--) {
            if (assignments[index] >= 0) {
                return assignments[index];
            }
        }
        return null;
    }

    private Integer nextAssignedAnchor(
            int[] assignments,
            int fromIndex
    ) {
        for (int index = fromIndex + 1; index < assignments.length; index++) {
            if (assignments[index] >= 0) {
                return assignments[index];
            }
        }
        return null;
    }

    private List<SourceSegment> segmentsOverlapping(
            List<SourceSegment> segments,
            double startSeconds,
            double endSeconds
    ) {
        return segments.stream()
                .filter(segment ->
                        segment.getEndTimeSeconds() > startSeconds
                                && segment.getStartTimeSeconds() < endSeconds)
                .toList();
    }

    private double overlapSeconds(
            SourceSegment segment,
            double startSeconds,
            double endSeconds
    ) {
        double start = Math.max(segment.getStartTimeSeconds(), startSeconds);
        double end = Math.min(segment.getEndTimeSeconds(), endSeconds);
        return Math.max(0.0, end - start);
    }

    private List<SourceSegment> normalizeSegments(
            List<SourceSegment> episodeSegments
    ) {
        if (episodeSegments == null || episodeSegments.isEmpty()) {
            throw new IllegalArgumentException(
                    "Episode SourceSegments are required for editorial materialization"
            );
        }

        List<SourceSegment> ordered = episodeSegments.stream()
                .filter(segment -> segment != null)
                .filter(segment -> segment.getId() != null)
                .filter(segment -> segment.getSegmentIndex() != null)
                .filter(segment -> segment.getStartTimeSeconds() != null)
                .filter(segment -> segment.getEndTimeSeconds() != null)
                .filter(segment -> segment.getEndTimeSeconds()
                        > segment.getStartTimeSeconds())
                .sorted(Comparator.comparing(SourceSegment::getSegmentIndex))
                .toList();

        if (ordered.isEmpty()) {
            throw new IllegalStateException(
                    "Episode SourceSegments do not contain usable timing metadata"
            );
        }

        return ordered;
    }

    private String pairKey(String afterAnchorKey, String beforeAnchorKey) {
        return afterAnchorKey + "->" + beforeAnchorKey;
    }

    private record Disposition(
            Integer anchorIndex,
            String gapKey,
            String gapPurpose
    ) {
        private static Disposition anchor(int anchorIndex) {
            return new Disposition(anchorIndex, null, null);
        }

        private static Disposition gap(String gapKey, String gapPurpose) {
            return new Disposition(null, gapKey, gapPurpose);
        }

        private boolean sameRun(Disposition other) {
            if (other == null) {
                return false;
            }
            if (anchorIndex != null || other.anchorIndex != null) {
                return anchorIndex != null
                        && anchorIndex.equals(other.anchorIndex);
            }
            return gapKey != null && gapKey.equals(other.gapKey);
        }
    }
}
