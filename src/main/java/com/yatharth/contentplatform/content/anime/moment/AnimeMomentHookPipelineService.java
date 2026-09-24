package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScriptWriter;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.moment.CandidateMomentFinder;
import com.yatharth.contentplatform.content.moment.CandidateMomentResult;
import com.yatharth.contentplatform.content.moment.creative.CreativeDirector;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequestFactory;
import com.yatharth.contentplatform.content.moment.script.StoryScript;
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
import java.util.stream.Collectors;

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

    /*
     * Temporarily shared.
     *
     * The next architectural extraction will move this behind an
     * AnimeMomentHookCreativeDirector once the script/retention pipeline has
     * been validated with a real render.
     */
    private final CreativeDirector creativeDirector;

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

        List<SourceSegment> selectedSegments =
                selectSegments(
                        episodeSegments,
                        strategy
                );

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

        StoryScript sharedScript =
                toSharedStoryScript(
                        animeScript
                );

        CreativePlan creativePlan =
                creativeDirector.direct(
                        sourceContent,
                        selectedSegments,
                        strategy,
                        sharedScript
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

        return new AnimeMomentHookPlanResponse(
                candidateResult.candidates(),
                selectedCandidate,
                strategy,
                animeScript,
                animeRenderRequest
        );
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

    private List<SourceSegment> selectSegments(
            List<SourceSegment> episodeSegments,
            MomentStoryStrategy strategy
    ) {

        Set<Long> selectedIds =
                Set.copyOf(
                        strategy.selectedSegmentIds()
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

    private StoryScript toSharedStoryScript(
            AnimeMomentHookScript script
    ) {

        /*
         * StoryScript still contains the historical field name
         * `endingQuestion`.
         *
         * For the shared CreativeDirector we place the anime
         * `engagementClose` into that compatibility field.
         *
         * It does NOT mean the anime ending has to be a question.
         */
        return new StoryScript(
                script.title(),
                script.hook(),
                script.narrationBlocks(),
                script.engagementClose(),
                script.estimatedNarrationDurationSeconds()
        );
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
                        + "-moment-hook-v2.mp4",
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