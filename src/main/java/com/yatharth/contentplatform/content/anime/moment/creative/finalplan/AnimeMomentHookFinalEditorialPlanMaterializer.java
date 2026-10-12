package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryBeat;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeFramingMode;
import com.yatharth.contentplatform.content.moment.creative.CreativeImageMotion;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.creative.CreativeVisual;
import com.yatharth.contentplatform.content.moment.creative.CreativeVisualType;
import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

/**
 * Deterministically turns an already-approved external final editorial plan into
 * the executable CreativePlan contract. No AI call occurs here.
 */
public class AnimeMomentHookFinalEditorialPlanMaterializer {

    private static final String SOURCE_AUDIO = "SOURCE_AUDIO";
    private static final String NARRATION_OVER_SOURCE = "NARRATION_OVER_SOURCE";
    private static final String NARRATION_STATIC = "NARRATION_STATIC";

    public AnimeMomentHookFinalEditorialPlanMaterialization materialize(
            AnimeMomentHookFinalEditorialPlanResponse response,
            List<SourceSegment> episodeSegments
    ) {
        if (response == null || response.plan() == null) {
            throw new IllegalArgumentException("Persisted final editorial plan is required");
        }

        AnimeMomentHookFinalEditorialPlanSubmission plan = response.plan();
        List<SourceSegment> segments = episodeSegments == null
                ? List.of()
                : episodeSegments.stream()
                        .filter(this::hasUsableTiming)
                        .sorted(Comparator.comparingInt(SourceSegment::getStartTimeSeconds))
                        .toList();

        List<CreativeScene> creativeScenes = new ArrayList<>();
        List<AnimeMomentHookStoryBeat> storyBeats = new ArrayList<>();
        List<String> narrationBlocks = new ArrayList<>();

        int narrationSeconds = 0;
        double exactDurationSeconds = 0.0;

        for (AnimeMomentHookFinalEditorialPlanSubmission.Scene scene : plan.scenes()) {
            String type = scene.type().trim().toUpperCase(Locale.ROOT);
            CreativeFramingMode framing = CreativeFramingMode.valueOf(
                    scene.framing().trim().toUpperCase(Locale.ROOT)
            );

            List<Long> segmentIds;
            Long startSegmentId;
            Long endSegmentId;

            if (SOURCE_AUDIO.equals(type)) {
                segmentIds = segmentIdsForRange(
                        segments,
                        scene.sourceStartTimeSeconds(),
                        scene.sourceEndTimeSeconds()
                );
                startSegmentId = first(segmentIds);
                endSegmentId = last(segmentIds);

                double duration = scene.sourceEndTimeSeconds()
                        - scene.sourceStartTimeSeconds();
                exactDurationSeconds += duration;

                creativeScenes.add(new CreativeScene(
                        scene.order(),
                        "PLAY_SOURCE",
                        Math.max(1, (int) Math.ceil(duration)),
                        segmentIds,
                        startSegmentId,
                        "NONE",
                        null,
                        null,
                        false,
                        "NORMAL",
                        null,
                        null,
                        null,
                        null,
                        scene.sourceStartTimeSeconds(),
                        scene.sourceEndTimeSeconds(),
                        null,
                        null,
                        null,
                        null,
                        videoVisual(framing, scene.pictureGrade())
                ));
            } else if (NARRATION_OVER_SOURCE.equals(type)) {
                double effectiveEnd = scene.sourceStartTimeSeconds()
                        + scene.durationSeconds();
                segmentIds = segmentIdsForRange(
                        segments,
                        scene.sourceStartTimeSeconds(),
                        effectiveEnd
                );
                startSegmentId = first(segmentIds);
                endSegmentId = last(segmentIds);
                narrationBlocks.add(scene.narrationText());
                narrationSeconds += scene.durationSeconds();
                exactDurationSeconds += scene.durationSeconds();

                creativeScenes.add(new CreativeScene(
                        scene.order(),
                        "NARRATION_OVER_SOURCE",
                        scene.durationSeconds(),
                        segmentIds,
                        startSegmentId,
                        "FINAL_NARRATION_" + scene.order(),
                        scene.narrationText(),
                        scene.narrationText(),
                        false,
                        captionStyle(scene.captionStyle()),
                        null,
                        null,
                        null,
                        null,
                        scene.sourceStartTimeSeconds(),
                        effectiveEnd,
                        null,
                        null,
                        null,
                        null,
                        videoVisual(framing, scene.pictureGrade())
                ));
            } else if (NARRATION_STATIC.equals(type)) {
                segmentIds = segmentIdsForFrame(
                        segments,
                        scene.sourceFrameTimeSeconds()
                );
                startSegmentId = first(segmentIds);
                endSegmentId = last(segmentIds);
                narrationBlocks.add(scene.narrationText());
                narrationSeconds += scene.durationSeconds();
                exactDurationSeconds += scene.durationSeconds();

                creativeScenes.add(new CreativeScene(
                        scene.order(),
                        "NARRATION",
                        scene.durationSeconds(),
                        segmentIds,
                        startSegmentId,
                        "FINAL_NARRATION_" + scene.order(),
                        scene.narrationText(),
                        scene.narrationText(),
                        false,
                        captionStyle(scene.captionStyle()),
                        null,
                        null,
                        null,
                        null,
                        scene.sourceFrameTimeSeconds(),
                        scene.sourceFrameTimeSeconds(),
                        null,
                        null,
                        null,
                        scene.sourceFrameTimeSeconds(),
                        videoVisual(framing, scene.pictureGrade())
                ));
            } else {
                throw new IllegalStateException(
                        "Unsupported persisted final editorial scene type=" + scene.type()
                );
            }

            storyBeats.add(new AnimeMomentHookStoryBeat(
                    scene.order(),
                    SOURCE_AUDIO.equals(type) ? "SOURCE_ANCHOR" : "COMPRESSIBLE_GAP",
                    SOURCE_AUDIO.equals(type) ? "SOURCE_AUDIO" : "NARRATION",
                    startSegmentId,
                    endSegmentId,
                    storySummary(scene),
                    value(scene.storyPurpose())
            ));
        }

        List<Long> storySegmentIds = segmentIdsForRange(
                segments,
                plan.storyStartSeconds(),
                plan.storyEndSeconds()
        );

        AnimeMomentHookStoryPlan storyPlan = new AnimeMomentHookStoryPlan(
                first(storySegmentIds),
                last(storySegmentIds),
                value(plan.editorialSummary()),
                List.copyOf(storyBeats)
        );

        AnimeMomentHookScript script = new AnimeMomentHookScript(
                response.candidateKey(),
                "",
                List.copyOf(narrationBlocks),
                "",
                narrationSeconds
        );

        CreativePlan creativePlan = new CreativePlan(
                Math.max(1, (int) Math.ceil(exactDurationSeconds)),
                List.copyOf(creativeScenes)
        );

        return new AnimeMomentHookFinalEditorialPlanMaterialization(
                response,
                storyPlan,
                script,
                creativePlan
        );
    }

    private List<Long> segmentIdsForRange(
            List<SourceSegment> segments,
            double start,
            double end
    ) {
        return segments.stream()
                .filter(segment -> segment.getStartTimeSeconds() < end - 0.01)
                .filter(segment -> segment.getEndTimeSeconds() > start + 0.01)
                .map(SourceSegment::getId)
                .filter(java.util.Objects::nonNull)
                .distinct()
                .toList();
    }

    private List<Long> segmentIdsForFrame(
            List<SourceSegment> segments,
            double frameTime
    ) {
        List<Long> containing = segments.stream()
                .filter(segment -> segment.getStartTimeSeconds() <= frameTime + 0.01)
                .filter(segment -> segment.getEndTimeSeconds() >= frameTime - 0.01)
                .map(SourceSegment::getId)
                .filter(java.util.Objects::nonNull)
                .distinct()
                .toList();

        if (!containing.isEmpty()) {
            return containing;
        }

        return segments.stream()
                .min(Comparator.comparingDouble(segment ->
                        Math.abs(midpoint(segment) - frameTime)
                ))
                .map(SourceSegment::getId)
                .map(List::of)
                .orElseGet(List::of);
    }

    private double midpoint(SourceSegment segment) {
        return (segment.getStartTimeSeconds() + segment.getEndTimeSeconds()) / 2.0;
    }

    private boolean hasUsableTiming(SourceSegment segment) {
        return segment != null
                && segment.getStartTimeSeconds() != null
                && segment.getEndTimeSeconds() != null
                && segment.getEndTimeSeconds() > segment.getStartTimeSeconds();
    }

    private Long first(List<Long> ids) {
        return ids == null || ids.isEmpty() ? null : ids.getFirst();
    }

    private Long last(List<Long> ids) {
        return ids == null || ids.isEmpty() ? null : ids.getLast();
    }

    private String captionStyle(String value) {
        String normalized = value(value).toUpperCase(Locale.ROOT);
        return normalized.isBlank() ? "NORMAL" : normalized;
    }

    private CreativeVisual videoVisual(
            CreativeFramingMode framing,
            String pictureGrade
    ) {
        return new CreativeVisual(
                CreativeVisualType.VIDEO,
                null,
                framing,
                CreativeImageMotion.STATIC,
                pictureGrade
        );
    }

    private String storySummary(AnimeMomentHookFinalEditorialPlanSubmission.Scene scene) {
        String purpose = value(scene.storyPurpose());
        if (!purpose.isBlank()) {
            return purpose;
        }
        if (scene.narrationText() != null && !scene.narrationText().isBlank()) {
            return scene.narrationText().trim();
        }
        return scene.type();
    }


    private String value(String text) {
        return text == null ? "" : text.trim();
    }
}
