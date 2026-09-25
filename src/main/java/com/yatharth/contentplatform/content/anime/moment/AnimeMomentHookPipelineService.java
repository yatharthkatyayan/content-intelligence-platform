package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScriptWriter;
import com.yatharth.contentplatform.content.anime.moment.creative.AnimeMomentHookCreativeDirector;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.moment.CandidateMomentFinder;
import com.yatharth.contentplatform.content.moment.CandidateMomentResult;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequestFactory;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategist;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.AnimeShortMode;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.Comparator;
import java.util.List;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class AnimeMomentHookPipelineService {

    private final SourceContentRepository sourceContentRepository;

    private final SourceSegmentationService sourceSegmentationService;

    private final CandidateMomentFinder candidateMomentFinder;

    /*
     * We intentionally reuse the existing strategist for this iteration.
     *
     * The current strategy output is already anime-aware and substantially
     * improved. We will extract it into an anime-only strategist after the
     * Moment Hook V2 render is validated.
     */
    private final MomentStoryStrategist momentStoryStrategist;

    private final AnimeMomentHookScriptWriter animeMomentHookScriptWriter;

    private final AnimeMomentHookCreativeDirector animeMomentHookCreativeDirector;

    private final CreativeRenderRequestFactory creativeRenderRequestFactory;

    public AnimeMomentHookPlanResponse createPlan(
            Long sourceContentId
    ) {

        SourceContent sourceContent =
                getSourceContent(
                        sourceContentId
                );

        validateAnimeSource(
                sourceContent
        );

        List<SourceSegment> episodeSegments =
                sourceSegmentationService.segment(
                        sourceContentId
                );

        if (episodeSegments.isEmpty()) {
            throw new IllegalStateException(
                    "Anime episode does not contain transcript segments"
            );
        }

        CandidateMomentResult candidateResult =
                candidateMomentFinder.find(
                        sourceContent,
                        episodeSegments
                );

        if (candidateResult == null
                || candidateResult.candidates() == null
                || candidateResult.candidates().isEmpty()) {

            throw new IllegalStateException(
                    "No anime candidate moments were generated"
            );
        }

        MomentStoryStrategy strategy =
                momentStoryStrategist.strategize(
                        sourceContent,
                        episodeSegments,
                        candidateResult.candidates(),
                        AnimeShortMode.MOMENT_HOOK.name()
                );

        validateStrategy(
                strategy
        );

        CandidateMoment selectedCandidate =
                resolveSelectedCandidate(
                        candidateResult.candidates(),
                        strategy
                );

        // The creative stages receive the complete winning candidate. Strategy
        // IDs express story focus; they must not erase action/reaction footage.
        List<SourceSegment> selectedSegments =
                selectCandidateSegments(episodeSegments, selectedCandidate);

        if (selectedSegments.isEmpty()) {
            throw new IllegalStateException(
                    "Anime strategy selected no usable source segments"
            );
        }

        AnimeMomentHookScript animeScript =
                animeMomentHookScriptWriter.write(
                        sourceContent,
                        episodeSegments,
                        selectedSegments,
                        strategy
                );

        CreativePlan creativePlan =
                animeMomentHookCreativeDirector.direct(
                        sourceContent,
                        selectedSegments,
                        strategy,
                        animeScript
                );

        CreativeRenderRequest baseRenderRequest =
                creativeRenderRequestFactory.create(
                        sourceContent,
                        creativePlan
                );

        CreativeRenderRequest animeRenderRequest =
                withAnimeMomentHookOutputName(
                        sourceContentId,
                        baseRenderRequest
                );

        /*
         * The AI's duration is only a creative estimate. Once the render
         * request has passed through AnimeCreativePlanNormalizer, Java owns
         * the executable timeline. Return that normalized timeline and its
         * deterministic duration so creativePlan and renderRequest cannot
         * disagree.
         */
        CreativePlan executableCreativePlan =
                buildExecutableCreativePlan(
                        animeRenderRequest
                );

        return new AnimeMomentHookPlanResponse(
                candidateResult.candidates(),
                selectedCandidate,
                strategy,
                animeScript,
                executableCreativePlan,
                animeRenderRequest
        );
    }


    CreativePlan buildExecutableCreativePlan(
            CreativeRenderRequest request
    ) {

        if (request == null
                || request.scenes() == null
                || request.scenes().isEmpty()) {

            throw new IllegalStateException(
                    "Anime render request must contain executable scenes"
            );
        }

        double exactDurationSeconds = 0.0;

        for (CreativeScene scene : request.scenes()) {
            exactDurationSeconds +=
                    executableSceneDurationSeconds(scene);
        }

        int executableDurationSeconds =
                (int) Math.ceil(exactDurationSeconds);

        if (executableDurationSeconds <= 0) {
            throw new IllegalStateException(
                    "Anime executable duration must be positive"
            );
        }

        if (executableDurationSeconds
                > AnimeShortMode.MOMENT_HOOK.maximumDurationSeconds()) {

            throw new IllegalStateException(
                    "Anime executable plan exceeds "
                            + AnimeShortMode.MOMENT_HOOK.maximumDurationSeconds()
                            + " seconds after normalization: "
                            + executableDurationSeconds
            );
        }

        return new CreativePlan(
                executableDurationSeconds,
                List.copyOf(request.scenes())
        );
    }

    double executableSceneDurationSeconds(
            CreativeScene scene
    ) {

        if (scene == null) {
            throw new IllegalStateException(
                    "Anime executable plan contains a null scene"
            );
        }

        /*
         * PLAY_SOURCE duration is determined by the actual normalized source
         * range. This is the exact bug that previously allowed an AI scene to
         * claim 20 seconds while selecting 40 seconds of anime footage.
         *
         * NARRATION_OVER_SOURCE is different: the moving source is only the
         * visual bed and the scene ends with generated narration, so its
         * planned final duration remains scene.durationSeconds(). The media
         * worker separately rejects voiceover that outlives the source range.
         */
        if ("PLAY_SOURCE".equals(scene.type())
                && scene.sourceStartTimeSeconds() != null
                && scene.sourceEndTimeSeconds() != null) {

            double duration =
                    scene.sourceEndTimeSeconds()
                            - scene.sourceStartTimeSeconds();

            if (duration <= 0) {
                throw new IllegalStateException(
                        "PLAY_SOURCE contains an invalid executable source range"
                );
            }

            return duration;
        }

        if (scene.durationSeconds() == null
                || scene.durationSeconds() <= 0) {

            throw new IllegalStateException(
                    "Anime executable scene duration must be positive"
            );
        }

        return scene.durationSeconds();
    }

    private SourceContent getSourceContent(
            Long sourceContentId
    ) {

        return sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(
                        () ->
                                new ResourceNotFoundException(
                                        "Source content not found with id: "
                                                + sourceContentId
                                )
                );
    }

    private void validateAnimeSource(
            SourceContent sourceContent
    ) {

        if (sourceContent.getUrl() == null
                || !sourceContent.getUrl()
                .trim()
                .toLowerCase()
                .startsWith("local-media:")) {

            throw new IllegalArgumentException(
                    "Anime Moment Hook currently requires a local-media anime source"
            );
        }
    }

    private void validateStrategy(
            MomentStoryStrategy strategy
    ) {

        if (strategy == null) {
            throw new IllegalStateException(
                    "Anime strategist returned no strategy"
            );
        }

        if (strategy.selectedSegmentIds() == null
                || strategy.selectedSegmentIds().isEmpty()) {

            throw new IllegalStateException(
                    "Anime strategist selected no source segments"
            );
        }

        if (isBlank(strategy.hook())) {
            throw new IllegalStateException(
                    "Anime strategy hook is required"
            );
        }

        if (isBlank(strategy.retentionStyle())) {
            throw new IllegalStateException(
                    "Anime strategy retentionStyle is required"
            );
        }

        if (isBlank(strategy.endingStyle())) {
            throw new IllegalStateException(
                    "Anime strategy endingStyle is required"
            );
        }

        if (isBlank(strategy.engagementClose())) {
            throw new IllegalStateException(
                    "Anime strategy engagementClose is required"
            );
        }
    }

    List<SourceSegment> selectCandidateSegments(
            List<SourceSegment> episodeSegments,
            CandidateMoment selectedCandidate
    ) {

        Set<Long> selectedIds =
                Set.copyOf(
                        selectedCandidate.segmentIds()
                );

        return episodeSegments.stream()
                .filter(
                        segment ->
                                selectedIds.contains(
                                        segment.getId()
                                )
                )
                .sorted(
                        Comparator.comparing(
                                SourceSegment::getSegmentIndex
                        )
                )
                .toList();
    }

    private CandidateMoment resolveSelectedCandidate(
            List<CandidateMoment> candidates,
            MomentStoryStrategy strategy
    ) {

        Set<Long> strategyIds =
                Set.copyOf(
                        strategy.selectedSegmentIds()
                );

        return candidates.stream()
                .max(
                        Comparator.comparingInt(
                                candidate ->
                                        overlapCount(
                                                candidate,
                                                strategyIds
                                        )
                        )
                )
                .orElseThrow(
                        () ->
                                new IllegalStateException(
                                        "Unable to resolve selected anime candidate"
                                )
                );
    }

    private int overlapCount(
            CandidateMoment candidate,
            Set<Long> strategyIds
    ) {

        if (candidate == null
                || candidate.segmentIds() == null) {
            return 0;
        }

        return (int) candidate.segmentIds()
                .stream()
                .filter(strategyIds::contains)
                .count();
    }

    private CreativeRenderRequest withAnimeMomentHookOutputName(
            Long sourceContentId,
            CreativeRenderRequest request
    ) {

        return new CreativeRenderRequest(
                request.sourceUrl(),
                request.scenes(),
                "content-"
                        + sourceContentId
                        + "-moment-hook-v3.mp4",
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                request.narrationPlaybackRate()
        );
    }

    private boolean isBlank(
            String value
    ) {

        return value == null
                || value.isBlank();
    }
}
