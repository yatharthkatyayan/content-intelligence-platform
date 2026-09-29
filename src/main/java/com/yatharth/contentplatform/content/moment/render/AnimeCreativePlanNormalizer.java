package com.yatharth.contentplatform.content.moment.render;

import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

@Component
public class AnimeCreativePlanNormalizer {

    private static final double MAX_MERGE_GAP_SECONDS = 2.5;
    private static final double MIN_PLAY_SOURCE_SECONDS = 0.35;
    private static final double TIMELINE_EPSILON_SECONDS = 0.02;

    public List<CreativeScene> normalize(List<CreativeScene> scenes) {
        return normalizeInternal(scenes, true);
    }

    /**
     * Phase 5B uses authoritative GPT editorial units. Adjacent PLAY_SOURCE units
     * must remain distinct even when their source ranges are close enough for the
     * legacy normalizer to merge them. All other technical normalization remains
     * enabled.
     */
    public List<CreativeScene> normalizePreservingEditorialBoundaries(
            List<CreativeScene> scenes
    ) {
        return normalizeInternal(scenes, false);
    }

    private List<CreativeScene> normalizeInternal(
            List<CreativeScene> scenes,
            boolean mergePlaySourceRuns
    ) {
        if (scenes == null || scenes.isEmpty()) {
            return List.of();
        }

        List<CreativeScene> normalized = new ArrayList<>();

        for (CreativeScene original : scenes) {
            CreativeScene current = correctSourceDuration(original);

            if (!normalized.isEmpty()) {
                CreativeScene previous = normalized.get(normalized.size() - 1);

                current = preventNarrationRewind(previous, current);
                current = preventMovingSourceOverlap(previous, current);

                if (mergePlaySourceRuns && canMergeSourceRuns(previous, current)) {
                    normalized.set(
                            normalized.size() - 1,
                            mergeSourceRuns(previous, current)
                    );
                    continue;
                }
            }

            normalized.add(current);
        }

        List<CreativeScene> reindexed = new ArrayList<>(normalized.size());
        for (int index = 0; index < normalized.size(); index++) {
            reindexed.add(withOrder(normalized.get(index), index));
        }

        return List.copyOf(reindexed);
    }

    private CreativeScene correctSourceDuration(CreativeScene scene) {
        if (!isMovingSource(scene)
                || scene.sourceStartTimeSeconds() == null
                || scene.sourceEndTimeSeconds() == null) {
            return scene;
        }

        double duration = scene.sourceEndTimeSeconds() - scene.sourceStartTimeSeconds();
        if (duration <= 0) {
            return scene;
        }

        return copy(
                scene,
                scene.order(),
                Math.max(1, (int) Math.ceil(duration)),
                scene.segmentIds(),
                scene.sourceStartTimeSeconds(),
                scene.sourceEndTimeSeconds(),
                scene.sourceText()
        );
    }

    private CreativeScene preventNarrationRewind(
            CreativeScene previous,
            CreativeScene current
    ) {
        if (!"NARRATION".equals(previous.type())
                || !isPlaySource(current)
                || previous.freezeTimeSeconds() == null
                || current.sourceStartTimeSeconds() == null
                || current.sourceEndTimeSeconds() == null) {
            return current;
        }

        double freezeTime = previous.freezeTimeSeconds();
        double start = current.sourceStartTimeSeconds();
        double end = current.sourceEndTimeSeconds();

        if (start >= freezeTime - TIMELINE_EPSILON_SECONDS) {
            return current;
        }

        double adjustedStart = Math.min(
                end - MIN_PLAY_SOURCE_SECONDS,
                freezeTime
        );

        if (adjustedStart <= start || end - adjustedStart < MIN_PLAY_SOURCE_SECONDS) {
            return current;
        }

        return copy(
                current,
                current.order(),
                Math.max(1, (int) Math.ceil(end - adjustedStart)),
                current.segmentIds(),
                adjustedStart,
                end,
                current.sourceText()
        );
    }

    private boolean canMergeSourceRuns(
            CreativeScene previous,
            CreativeScene current
    ) {
        if (!isPlaySource(previous) || !isPlaySource(current)) {
            return false;
        }

        if (!sameVideoFraming(previous, current)) {
            return false;
        }

        if (previous.sourceStartTimeSeconds() == null
                || previous.sourceEndTimeSeconds() == null
                || current.sourceStartTimeSeconds() == null
                || current.sourceEndTimeSeconds() == null) {
            return false;
        }

        double gap = current.sourceStartTimeSeconds() - previous.sourceEndTimeSeconds();
        return gap <= MAX_MERGE_GAP_SECONDS;
    }

    private CreativeScene preventMovingSourceOverlap(
            CreativeScene previous,
            CreativeScene current
    ) {
        if (!isMovingSource(previous)
                || !isMovingSource(current)
                || previous.sourceEndTimeSeconds() == null
                || current.sourceStartTimeSeconds() == null
                || current.sourceEndTimeSeconds() == null) {
            return current;
        }

        double previousEnd = previous.sourceEndTimeSeconds();
        double start = current.sourceStartTimeSeconds();
        double end = current.sourceEndTimeSeconds();
        if (start >= previousEnd - TIMELINE_EPSILON_SECONDS
                || end < previousEnd) {
            return current;
        }

        double adjustedStart = Math.min(end - MIN_PLAY_SOURCE_SECONDS, previousEnd);
        if (adjustedStart <= start || end - adjustedStart < MIN_PLAY_SOURCE_SECONDS) {
            return current;
        }
        return copy(current, current.order(),
                Math.max(1, (int) Math.ceil(end - adjustedStart)),
                current.segmentIds(), adjustedStart, end, current.sourceText());
    }

    private CreativeScene mergeSourceRuns(
            CreativeScene first,
            CreativeScene second
    ) {
        double start = Math.min(
                first.sourceStartTimeSeconds(),
                second.sourceStartTimeSeconds()
        );
        double end = Math.max(
                first.sourceEndTimeSeconds(),
                second.sourceEndTimeSeconds()
        );

        Set<Long> segmentIds = new LinkedHashSet<>();
        if (first.segmentIds() != null) {
            segmentIds.addAll(first.segmentIds());
        }
        if (first.sourceSegmentId() != null) {
            segmentIds.add(first.sourceSegmentId());
        }
        if (second.segmentIds() != null) {
            segmentIds.addAll(second.segmentIds());
        }
        if (second.sourceSegmentId() != null) {
            segmentIds.add(second.sourceSegmentId());
        }

        String combinedSourceText = joinSourceText(
                first.sourceText(),
                second.sourceText()
        );

        return copy(
                first,
                first.order(),
                Math.max(1, (int) Math.ceil(end - start)),
                List.copyOf(segmentIds),
                start,
                end,
                combinedSourceText
        );
    }

    private CreativeScene withOrder(CreativeScene scene, int order) {
        return new CreativeScene(
                order,
                scene.type(),
                scene.durationSeconds(),
                scene.segmentIds(),
                scene.sourceSegmentId(),
                scene.scriptTextRef(),
                scene.voiceoverText(),
                scene.captionText(),
                scene.blurBackground(),
                scene.captionStyle(),
                scene.sourceStartWordIndex(),
                scene.sourceEndWordIndex(),
                scene.sourceStartWord(),
                scene.sourceEndWord(),
                scene.sourceStartTimeSeconds(),
                scene.sourceEndTimeSeconds(),
                scene.sourceText(),
                scene.freezeWordIndex(),
                scene.freezeWord(),
                scene.freezeTimeSeconds(),
                scene.visual()
        );
    }

    private CreativeScene copy(
            CreativeScene scene,
            Integer order,
            Integer durationSeconds,
            List<Long> segmentIds,
            Double sourceStartTimeSeconds,
            Double sourceEndTimeSeconds,
            String sourceText
    ) {
        return new CreativeScene(
                order,
                scene.type(),
                durationSeconds,
                segmentIds,
                scene.sourceSegmentId(),
                scene.scriptTextRef(),
                scene.voiceoverText(),
                scene.captionText(),
                scene.blurBackground(),
                scene.captionStyle(),
                scene.sourceStartWordIndex(),
                scene.sourceEndWordIndex(),
                scene.sourceStartWord(),
                scene.sourceEndWord(),
                sourceStartTimeSeconds,
                sourceEndTimeSeconds,
                sourceText,
                scene.freezeWordIndex(),
                scene.freezeWord(),
                scene.freezeTimeSeconds(),
                scene.visual()
        );
    }


    private boolean sameVideoFraming(
            CreativeScene first,
            CreativeScene second
    ) {
        String firstFraming = first.visual() == null
                || first.visual().framing() == null
                ? "FIT_BLUR"
                : first.visual().framing().name();
        String secondFraming = second.visual() == null
                || second.visual().framing() == null
                ? "FIT_BLUR"
                : second.visual().framing().name();
        return firstFraming.equals(secondFraming);
    }

    private boolean isPlaySource(CreativeScene scene) {
        return scene != null && "PLAY_SOURCE".equals(scene.type());
    }

    private boolean isMovingSource(CreativeScene scene) {
        return scene != null && ("PLAY_SOURCE".equals(scene.type())
                || "NARRATION_OVER_SOURCE".equals(scene.type()));
    }

    private String joinSourceText(String first, String second) {
        if (first == null || first.isBlank()) {
            return second;
        }
        if (second == null || second.isBlank()) {
            return first;
        }
        return first + " " + second;
    }
}
