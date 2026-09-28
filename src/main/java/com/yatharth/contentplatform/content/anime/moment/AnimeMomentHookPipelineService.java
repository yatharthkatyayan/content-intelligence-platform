package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.ai.AiImageInput;
import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScriptWriter;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlanner;
import com.yatharth.contentplatform.content.anime.moment.creative.AnimeMomentHookCreativeDirector;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.moment.CandidateMomentFinder;
import com.yatharth.contentplatform.content.moment.CandidateMomentResult;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.moment.render.AnimeCreativePlanNormalizer;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequestFactory;
import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.content.moment.render.VideoShotEdit;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategist;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.AnimeShortMode;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptCacheService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.anime.video.AnimeEpisodeVideoAnalysisService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import lombok.extern.slf4j.Slf4j;

import java.util.Comparator;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Set;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeMomentHookPipelineService {

    private static final double MOMENT_HOOK_NARRATION_PLAYBACK_RATE = 1.0;

    private static final double TRANSCRIPT_DUPLICATE_SCAN_BACK_SECONDS = 0.75;
    private static final double TRANSCRIPT_DUPLICATE_START_TOLERANCE_SECONDS = 0.20;
    private static final double TRANSCRIPT_DUPLICATE_END_TOLERANCE_SECONDS = 0.25;
    private static final double MIN_SOURCE_DIALOGUE_CONFIDENCE = 0.10;

    private final SourceContentRepository sourceContentRepository;

    private final SourceSegmentationService sourceSegmentationService;

    private final CandidateMomentFinder candidateMomentFinder;

    /*
     * We intentionally reuse the existing strategist for this iteration.
     *
     * The current strategy output is already anime-aware and substantially
     * improved. We will extract it into an anime-only strategist after the
     * story-compression Moment Hook render is validated.
     */
    private final MomentStoryStrategist momentStoryStrategist;

    private final AnimeMomentHookStoryPlanner animeMomentHookStoryPlanner;

    private final AnimeMomentHookScriptWriter animeMomentHookScriptWriter;

    private final AnimeMomentHookCreativeDirector animeMomentHookCreativeDirector;

    private final CreativeRenderRequestFactory creativeRenderRequestFactory;

    private final AnimeCreativePlanNormalizer animeCreativePlanNormalizer;

    private final AnimeDubTranscriptCacheService animeDubTranscriptCacheService;

    private final LocalAnimeMediaClient localAnimeMediaClient;

    private final AnimeEpisodeVideoAnalysisService animeEpisodeVideoAnalysisService;

    public AnimeMomentHookPlanResponse createPlan(
            Long sourceContentId
    ) {

        SourceContent sourceContent =
                getSourceContent(sourceContentId);

        validateAnimeSource(sourceContent);

        List<SourceSegment> episodeSegments =
                loadEpisodeSegments(sourceContentId);

        List<CandidateMoment> candidates =
                findCandidates(
                        sourceContent,
                        episodeSegments
                );

        MomentStoryStrategy strategy =
                momentStoryStrategist.strategize(
                        sourceContent,
                        episodeSegments,
                        candidates,
                        AnimeShortMode.MOMENT_HOOK.name()
                );

        validateStrategy(strategy);

        CandidateMoment selectedCandidate =
                resolveSelectedCandidate(
                        candidates,
                        strategy
                );

        return buildPlan(
                sourceContentId,
                sourceContent,
                episodeSegments,
                candidates,
                selectedCandidate,
                strategy
        );
    }

    public List<CandidateMoment> discoverCandidates(
            Long sourceContentId
    ) {
        SourceContent sourceContent =
                getSourceContent(sourceContentId);

        validateAnimeSource(sourceContent);

        List<SourceSegment> episodeSegments =
                loadEpisodeSegments(sourceContentId);

        return findCandidates(
                sourceContent,
                episodeSegments
        );
    }

    public AnimeMomentHookPlanResponse createPlanForCandidate(
            Long sourceContentId,
            CandidateMoment candidate
    ) {
        if (candidate == null
                || candidate.segmentIds() == null
                || candidate.segmentIds().isEmpty()) {
            throw new IllegalArgumentException(
                    "Anime Moment Hook candidate with segment IDs is required"
            );
        }

        SourceContent sourceContent =
                getSourceContent(sourceContentId);

        validateAnimeSource(sourceContent);

        List<SourceSegment> episodeSegments =
                loadEpisodeSegments(sourceContentId);

        List<CandidateMoment> candidateOnly =
                List.of(candidate);

        MomentStoryStrategy strategy =
                momentStoryStrategist.strategize(
                        sourceContent,
                        episodeSegments,
                        candidateOnly,
                        AnimeShortMode.MOMENT_HOOK.name()
                );

        validateStrategy(strategy);

        CandidateMoment selectedCandidate =
                resolveSelectedCandidate(
                        candidateOnly,
                        strategy
                );

        return buildPlan(
                sourceContentId,
                sourceContent,
                episodeSegments,
                candidateOnly,
                selectedCandidate,
                strategy
        );
    }

    private List<SourceSegment> loadEpisodeSegments(
            Long sourceContentId
    ) {
        List<SourceSegment> episodeSegments =
                sourceSegmentationService.segment(
                        sourceContentId
                );

        if (episodeSegments.isEmpty()) {
            throw new IllegalStateException(
                    "Anime episode does not contain transcript segments"
            );
        }

        return episodeSegments;
    }

    private List<CandidateMoment> findCandidates(
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments
    ) {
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

        return List.copyOf(candidateResult.candidates());
    }

    private AnimeMomentHookPlanResponse buildPlan(
            Long sourceContentId,
            SourceContent sourceContent,
            List<SourceSegment> episodeSegments,
            List<CandidateMoment> responseCandidates,
            CandidateMoment selectedCandidate,
            MomentStoryStrategy strategy
    ) {
        /*
         * The selected candidate is the nucleus of the Moment Hook, not the
         * final edit boundary. Story compression first discovers the complete
         * chronological mini-story around that candidate.
         */
        AnimeMomentHookStoryPlan storyPlan =
                animeMomentHookStoryPlanner.plan(
                        sourceContent,
                        episodeSegments,
                        selectedCandidate,
                        strategy
                );

        List<SourceSegment> selectedSegments =
                selectStoryRangeSegments(
                        episodeSegments,
                        storyPlan
                );

        if (selectedSegments.isEmpty()) {
            throw new IllegalStateException(
                    "Anime story-compression plan selected no usable source segments"
            );
        }

        AnimeMomentHookScript animeScript =
                animeMomentHookScriptWriter.write(
                        sourceContent,
                        episodeSegments,
                        selectedSegments,
                        strategy,
                        storyPlan
                );

        List<AiImageInput> visualContextImages =
                loadVisualContextImages(
                        sourceContent,
                        selectedSegments
                );

        CreativePlan creativePlan =
                animeMomentHookCreativeDirector.direct(
                        sourceContent,
                        selectedSegments,
                        strategy,
                        animeScript,
                        storyPlan,
                        visualContextImages
                );

        CreativeRenderRequest baseRenderRequest =
                creativeRenderRequestFactory.create(
                        sourceContent,
                        creativePlan
                );

        List<AnimeDubTranscriptSnapshot> dubTranscriptWindows =
                animeDubTranscriptCacheService.getOrCreateForScenes(
                        sourceContent,
                        baseRenderRequest.scenes()
                );

        List<SourceDialogueWord> absoluteDubWords =
                cleanDialogueWords(
                        mergeTranscriptWords(dubTranscriptWindows),
                        selectedSegments,
                        strategy,
                        animeScript
                );

        List<CreativeScene> refinedScenes =
                animeCreativePlanNormalizer.normalize(
                        refinePlaySourceBoundaries(
                                baseRenderRequest.scenes(),
                                absoluteDubWords
                        )
                );

        CreativeRenderRequest refinedRenderRequest =
                withScenes(
                        baseRenderRequest,
                        refinedScenes
                );

        CreativeRenderRequest captionReadyRenderRequest =
                withSourceDialogueWords(
                        refinedRenderRequest,
                        selectSourceDialogueWords(
                                absoluteDubWords,
                                refinedScenes
                        )
                );

        CreativeRenderRequest shotAwareRenderRequest =
                withVideoShotEdits(
                        captionReadyRenderRequest,
                        analyzeVideoShots(
                                sourceContent,
                                refinedScenes
                        )
                );

        CreativeRenderRequest namedRenderRequest =
                withAnimeMomentHookOutputName(
                        sourceContentId,
                        shotAwareRenderRequest
                );

        CreativeRenderRequest animeRenderRequest =
                withNarrationPlaybackRate(
                        namedRenderRequest,
                        MOMENT_HOOK_NARRATION_PLAYBACK_RATE
                );

        CreativePlan executableCreativePlan =
                buildExecutableCreativePlan(
                        animeRenderRequest
                );

        return new AnimeMomentHookPlanResponse(
                responseCandidates,
                selectedCandidate,
                strategy,
                storyPlan,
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

    List<SourceSegment> selectStoryRangeSegments(
            List<SourceSegment> episodeSegments,
            AnimeMomentHookStoryPlan storyPlan
    ) {
        if (episodeSegments == null
                || episodeSegments.isEmpty()) {
            return List.of();
        }

        if (storyPlan == null
                || storyPlan.narrativeStartSegmentId() == null
                || storyPlan.narrativeEndSegmentId() == null) {
            throw new IllegalArgumentException(
                    "Anime story-compression range is required"
            );
        }

        SourceSegment start = episodeSegments.stream()
                .filter(segment ->
                        storyPlan.narrativeStartSegmentId()
                                .equals(segment.getId()))
                .findFirst()
                .orElseThrow(() ->
                        new IllegalStateException(
                                "Anime story start segment was not found"
                        ));

        SourceSegment end = episodeSegments.stream()
                .filter(segment ->
                        storyPlan.narrativeEndSegmentId()
                                .equals(segment.getId()))
                .findFirst()
                .orElseThrow(() ->
                        new IllegalStateException(
                                "Anime story end segment was not found"
                        ));

        int startIndex = start.getSegmentIndex();
        int endIndex = end.getSegmentIndex();

        if (startIndex > endIndex) {
            throw new IllegalStateException(
                    "Anime story-compression range is not chronological"
            );
        }

        return episodeSegments.stream()
                .filter(segment ->
                        segment.getSegmentIndex() >= startIndex
                                && segment.getSegmentIndex() <= endIndex)
                .sorted(Comparator.comparing(SourceSegment::getSegmentIndex))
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
                        + "-moment-hook-v4-1-story-compression.mp4",
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                request.narrationPlaybackRate(),
                request.sourceDialogueWords(),
                request.videoShotEdits()
        );
    }

    private CreativeRenderRequest withNarrationPlaybackRate(
            CreativeRenderRequest request,
            double narrationPlaybackRate
    ) {
        return new CreativeRenderRequest(
                request.sourceUrl(),
                request.scenes(),
                request.outputName(),
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                narrationPlaybackRate,
                request.sourceDialogueWords(),
                request.videoShotEdits()
        );
    }

    private CreativeRenderRequest withScenes(
            CreativeRenderRequest request,
            List<CreativeScene> scenes
    ) {
        return new CreativeRenderRequest(
                request.sourceUrl(),
                scenes,
                request.outputName(),
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                request.narrationPlaybackRate(),
                request.sourceDialogueWords(),
                request.videoShotEdits()
        );
    }

    private CreativeRenderRequest withSourceDialogueWords(
            CreativeRenderRequest request,
            List<SourceDialogueWord> words
    ) {
        return new CreativeRenderRequest(
                request.sourceUrl(),
                request.scenes(),
                request.outputName(),
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                request.narrationPlaybackRate(),
                words,
                request.videoShotEdits()
        );
    }

    private CreativeRenderRequest withVideoShotEdits(
            CreativeRenderRequest request,
            List<VideoShotEdit> edits
    ) {
        return new CreativeRenderRequest(
                request.sourceUrl(),
                request.scenes(),
                request.outputName(),
                request.imageFramingPolicy(),
                request.videoFramingPolicy(),
                request.outputFrameRate(),
                request.narrationPlaybackRate(),
                request.sourceDialogueWords(),
                edits
        );
    }

    private List<AiImageInput> loadVisualContextImages(
            SourceContent sourceContent,
            List<SourceSegment> selectedSegments
    ) {
        if (sourceContent == null
                || selectedSegments == null
                || selectedSegments.isEmpty()) {
            return List.of();
        }

        double startTimeSeconds =
                selectedSegments.stream()
                        .filter(segment -> segment != null
                                && segment.getStartTimeSeconds() != null)
                        .mapToDouble(SourceSegment::getStartTimeSeconds)
                        .min()
                        .orElse(Double.NaN);

        double endTimeSeconds =
                selectedSegments.stream()
                        .filter(segment -> segment != null
                                && segment.getEndTimeSeconds() != null)
                        .mapToDouble(SourceSegment::getEndTimeSeconds)
                        .max()
                        .orElse(Double.NaN);

        if (!Double.isFinite(startTimeSeconds)
                || !Double.isFinite(endTimeSeconds)
                || endTimeSeconds <= startTimeSeconds) {
            return List.of();
        }

        try {
            LocalAnimeMediaClient.VisualContext visualContext =
                    localAnimeMediaClient.visualContext(
                            localMediaRelativePath(sourceContent.getUrl()),
                            startTimeSeconds,
                            endTimeSeconds,
                            visualContextSampleCount(
                                    startTimeSeconds,
                                    endTimeSeconds
                            )
                    );

            if (visualContext == null
                    || visualContext.samples() == null
                    || visualContext.samples().isEmpty()) {
                return List.of();
            }

            List<AiImageInput> images =
                    visualContext.samples().stream()
                            .filter(sample -> sample != null
                                    && sample.base64Data() != null
                                    && !sample.base64Data().isBlank())
                            .map(sample -> new AiImageInput(
                                    "ANIME FRAME sample="
                                            + String.format(
                                            Locale.ROOT,
                                            "%.3fs",
                                            sample.sampleTimeSeconds()
                                    )
                                            + " | source shot="
                                            + String.format(
                                            Locale.ROOT,
                                            "%.3f-%.3fs",
                                            sample.shotStartTimeSeconds(),
                                            sample.shotEndTimeSeconds()
                                    ),
                                    sample.mimeType() == null
                                            || sample.mimeType().isBlank()
                                            ? "image/jpeg"
                                            : sample.mimeType(),
                                    sample.base64Data()
                            ))
                            .toList();

            log.info(
                    "[ANIME-VISUAL-CONTEXT] Loaded {} representative frames for candidate range {}..{}",
                    images.size(),
                    startTimeSeconds,
                    endTimeSeconds
            );

            return images;

        } catch (RuntimeException exception) {
            /*
             * Visual context improves creative selection but is not required
             * for a renderable plan. Fall back to transcript/timestamp planning
             * rather than failing the whole Moment Hook pipeline.
             */
            log.warn(
                    "[ANIME-VISUAL-CONTEXT] Visual sampling unavailable; continuing with transcript-only creative planning",
                    exception
            );
            return List.of();
        }
    }

    private List<VideoShotEdit> analyzeVideoShots(
            SourceContent sourceContent,
            List<CreativeScene> scenes
    ) {
        if (sourceContent == null || scenes == null || scenes.isEmpty()) {
            return List.of();
        }

        try {
            if (animeEpisodeVideoAnalysisService != null) {
                List<VideoShotEdit> cached =
                        animeEpisodeVideoAnalysisService.findEditsForScenes(
                                sourceContent,
                                scenes
                        );

                if (!cached.isEmpty()) {
                    log.info(
                            "[ANIME-SHOT] Reusing {} cached episode-level shot edits. sourceContentId={}",
                            cached.size(),
                            sourceContent.getId()
                    );
                    return cached;
                }
            }
        } catch (RuntimeException exception) {
            log.warn(
                    "[ANIME-SHOT] Cached episode analysis unavailable; falling back to candidate-range analysis",
                    exception
            );
        }

        String relativePath = localMediaRelativePath(sourceContent.getUrl());
        List<LocalAnimeMediaClient.ShotAnalysisSceneRequest> requests = scenes.stream()
                .filter(scene -> scene != null
                        && ("PLAY_SOURCE".equals(scene.type())
                        || "NARRATION_OVER_SOURCE".equals(scene.type())))
                .filter(scene -> scene.sourceStartTimeSeconds() != null
                        && scene.sourceEndTimeSeconds() != null
                        && scene.sourceEndTimeSeconds() - scene.sourceStartTimeSeconds() >= 2.0)
                .map(scene -> new LocalAnimeMediaClient.ShotAnalysisSceneRequest(
                        scene.order(),
                        scene.sourceStartTimeSeconds(),
                        scene.sourceEndTimeSeconds()
                ))
                .toList();
        if (requests.isEmpty()) {
            return List.of();
        }
        try {
            LocalAnimeMediaClient.ShotAnalysis analysis =
                    localAnimeMediaClient.shotAnalysis(relativePath, requests);
            if (analysis == null || analysis.edits() == null) {
                return List.of();
            }
            return analysis.edits().stream()
                    .map(edit -> new VideoShotEdit(
                            edit.sceneOrder(), edit.startTimeSeconds(), edit.endTimeSeconds(),
                            edit.framing(), edit.motion(), edit.faceCount(), edit.focusX(), edit.confidence()
                    ))
                    .toList();
        } catch (RuntimeException exception) {
            log.warn("[ANIME-SHOT] Visual analysis unavailable; retaining PORTRAIT_CENTER fallback", exception);
            return List.of();
        }
    }

    private int visualContextSampleCount(
            double startTimeSeconds,
            double endTimeSeconds
    ) {
        double durationSeconds = Math.max(
                0.0,
                endTimeSeconds - startTimeSeconds
        );

        int durationAwareSamples =
                (int) Math.ceil(durationSeconds / 12.0);

        // The media-worker visual-context endpoint accepts at most 18 samples.
        // Keep the application contract within that renderer capability instead
        // of letting long candidates fail with HTTP 422.
        return Math.max(
                6,
                Math.min(18, durationAwareSamples)
        );
    }

    private String localMediaRelativePath(String sourceUrl) {
        if (sourceUrl == null || !sourceUrl.toLowerCase(Locale.ROOT).startsWith("local-media:///")) {
            throw new IllegalStateException("Anime shot analysis requires local-media:/// source URL");
        }
        return java.net.URLDecoder.decode(
                sourceUrl.substring("local-media:///".length()),
                java.nio.charset.StandardCharsets.UTF_8
        );
    }

    List<SourceDialogueWord> cleanDialogueWords(
            List<SourceDialogueWord> words,
            List<SourceSegment> selectedSegments,
            MomentStoryStrategy strategy,
            AnimeMomentHookScript script
    ) {
        if (words == null || words.isEmpty()) {
            return List.of();
        }
        Set<String> canonical = new java.util.LinkedHashSet<>();
        java.util.Map<String, String> canonicalByLower = new java.util.LinkedHashMap<>();
        java.util.function.Consumer<String> collect = text -> {
            if (text == null) return;
            java.util.regex.Matcher matcher = java.util.regex.Pattern
                    .compile("\\b[\\p{L}][\\p{L}'’-]{3,}\\b")
                    .matcher(text);
            while (matcher.find()) {
                String token = matcher.group();
                if (Character.isUpperCase(token.codePointAt(0))) {
                    canonical.add(token);
                    canonicalByLower.putIfAbsent(token.toLowerCase(Locale.ROOT), token);
                }
            }
        };
        if (selectedSegments != null) selectedSegments.forEach(segment -> collect.accept(segment.getText()));
        if (strategy != null) {
            collect.accept(strategy.coreFact()); collect.accept(strategy.hook()); collect.accept(strategy.creativeAngle());
            if (strategy.storyBeats() != null) strategy.storyBeats().forEach(collect);
        }
        if (script != null) {
            collect.accept(script.title()); collect.accept(script.hook()); collect.accept(script.engagementClose());
            if (script.narrationBlocks() != null) script.narrationBlocks().forEach(collect);
        }
        List<SourceDialogueWord> cleaned = new ArrayList<>(words.size());
        for (SourceDialogueWord word : words) {
            String raw = word.text();
            String core = normalizeDialogueToken(raw);
            String replacement = canonicalByLower.get(core);
            if (replacement == null && !core.isBlank()) {
                replacement = closestCanonicalToken(core, canonical);
            }
            String text = replacement == null ? raw : replaceDialogueCore(raw, replacement);
            cleaned.add(new SourceDialogueWord(
                    cleaned.size(), text, word.startTimeSeconds(), word.endTimeSeconds(), word.confidence()
            ));
        }
        return List.copyOf(cleaned);
    }

    private String closestCanonicalToken(String token, Set<String> canonical) {
        String best = null;
        double bestScore = 0.0;
        for (String candidate : canonical) {
            String normalized = candidate.toLowerCase(Locale.ROOT);
            if (normalized.equals(token)) return candidate;
            int distance = levenshtein(token, normalized);
            double score = 1.0 - (double) distance / Math.max(token.length(), normalized.length());
            boolean prefixMatch = token.length() >= 4
                    && (normalized.startsWith(token) || token.startsWith(normalized));
            if ((score >= 0.72 || prefixMatch) && score > bestScore) {
                bestScore = score;
                best = candidate;
            }
        }
        return best;
    }

    private int levenshtein(String left, String right) {
        int[] previous = new int[right.length() + 1];
        for (int j = 0; j <= right.length(); j++) previous[j] = j;
        for (int i = 1; i <= left.length(); i++) {
            int[] current = new int[right.length() + 1];
            current[0] = i;
            for (int j = 1; j <= right.length(); j++) {
                int cost = left.charAt(i - 1) == right.charAt(j - 1) ? 0 : 1;
                current[j] = Math.min(Math.min(current[j - 1] + 1, previous[j] + 1), previous[j - 1] + cost);
            }
            previous = current;
        }
        return previous[right.length()];
    }

    private String replaceDialogueCore(String raw, String replacement) {
        if (raw == null || raw.isBlank()) return raw;
        int start = 0;
        while (start < raw.length() && !Character.isLetterOrDigit(raw.charAt(start))) start++;
        int end = raw.length();
        while (end > start && !Character.isLetterOrDigit(raw.charAt(end - 1))) end--;
        return raw.substring(0, start) + replacement + raw.substring(end);
    }

    List<SourceDialogueWord> mergeTranscriptWords(
            List<AnimeDubTranscriptSnapshot> snapshots
    ) {
        if (snapshots == null || snapshots.isEmpty()) {
            return List.of();
        }

        List<SourceDialogueWord> sorted = snapshots.stream()
                .filter(snapshot -> snapshot != null && snapshot.words() != null)
                .flatMap(snapshot -> snapshot.words().stream())
                .filter(word -> word != null)
                .filter(word -> word.text() != null && !word.text().isBlank())
                .filter(this::hasUsableDialogueConfidence)
                .sorted(Comparator
                        .comparingDouble(SourceDialogueWord::startTimeSeconds)
                        .thenComparingDouble(SourceDialogueWord::endTimeSeconds)
                        .thenComparing(SourceDialogueWord::text))
                .toList();

        List<SourceDialogueWord> merged = new ArrayList<>();

        for (SourceDialogueWord candidate : sorted) {
            int duplicateIndex = findFuzzyTranscriptDuplicate(
                    merged,
                    candidate
            );

            if (duplicateIndex >= 0) {
                SourceDialogueWord existing =
                        merged.get(duplicateIndex);

                if (dialogueConfidence(candidate)
                        > dialogueConfidence(existing)) {
                    merged.set(
                            duplicateIndex,
                            candidate
                    );
                }

                continue;
            }

            merged.add(candidate);
        }

        merged.sort(Comparator
                .comparingDouble(SourceDialogueWord::startTimeSeconds)
                .thenComparingDouble(SourceDialogueWord::endTimeSeconds)
                .thenComparing(SourceDialogueWord::text));

        List<SourceDialogueWord> reindexed =
                new ArrayList<>(merged.size());

        for (int index = 0; index < merged.size(); index++) {
            SourceDialogueWord word = merged.get(index);

            reindexed.add(new SourceDialogueWord(
                    index,
                    word.text(),
                    word.startTimeSeconds(),
                    word.endTimeSeconds(),
                    word.confidence()
            ));
        }

        return List.copyOf(reindexed);
    }

    private boolean hasUsableDialogueConfidence(
            SourceDialogueWord word
    ) {
        return word.confidence() == null
                || word.confidence() >= MIN_SOURCE_DIALOGUE_CONFIDENCE;
    }

    private int findFuzzyTranscriptDuplicate(
            List<SourceDialogueWord> merged,
            SourceDialogueWord candidate
    ) {
        String candidateText =
                normalizeDialogueToken(candidate.text());

        for (int index = merged.size() - 1; index >= 0; index--) {
            SourceDialogueWord existing = merged.get(index);

            if (candidate.startTimeSeconds()
                    - existing.endTimeSeconds()
                    > TRANSCRIPT_DUPLICATE_SCAN_BACK_SECONDS) {
                break;
            }

            if (!normalizeDialogueToken(existing.text())
                    .equals(candidateText)) {
                continue;
            }

            double overlapSeconds = Math.min(
                    existing.endTimeSeconds(),
                    candidate.endTimeSeconds()
            ) - Math.max(
                    existing.startTimeSeconds(),
                    candidate.startTimeSeconds()
            );

            double shorterDuration = Math.min(
                    existing.endTimeSeconds()
                            - existing.startTimeSeconds(),
                    candidate.endTimeSeconds()
                            - candidate.startTimeSeconds()
            );

            boolean substantiallyOverlapping =
                    shorterDuration > 0.0
                            && overlapSeconds
                            >= shorterDuration * 0.50;

            boolean nearlySameTiming =
                    Math.abs(
                            existing.startTimeSeconds()
                                    - candidate.startTimeSeconds()
                    ) <= TRANSCRIPT_DUPLICATE_START_TOLERANCE_SECONDS
                            && Math.abs(
                            existing.endTimeSeconds()
                                    - candidate.endTimeSeconds()
                    ) <= TRANSCRIPT_DUPLICATE_END_TOLERANCE_SECONDS;

            if (substantiallyOverlapping || nearlySameTiming) {
                return index;
            }
        }

        return -1;
    }

    private String normalizeDialogueToken(String text) {
        return text == null
                ? ""
                : text.trim()
                .toLowerCase(Locale.ROOT)
                .replace("’", "'")
                .replaceAll(
                        "^[^\\p{L}\\p{N}']+|[^\\p{L}\\p{N}']+$",
                        ""
                );
    }

    private double dialogueConfidence(
            SourceDialogueWord word
    ) {
        return word.confidence() == null
                ? -1.0
                : word.confidence();
    }

    List<CreativeScene> refinePlaySourceBoundaries(
            List<CreativeScene> scenes,
            List<SourceDialogueWord> absoluteWords
    ) {
        if (scenes == null || scenes.isEmpty()
                || absoluteWords == null || absoluteWords.isEmpty()) {
            return scenes == null ? List.of() : List.copyOf(scenes);
        }

        List<SourceDialogueWord> sortedWords = absoluteWords.stream()
                .sorted(Comparator
                        .comparingDouble(SourceDialogueWord::startTimeSeconds)
                        .thenComparingDouble(SourceDialogueWord::endTimeSeconds))
                .toList();

        List<CreativeScene> refined = new ArrayList<>(scenes.size());
        for (CreativeScene scene : scenes) {
            refined.add(refinePlaySourceBoundary(scene, sortedWords));
        }
        return List.copyOf(refined);
    }

    private CreativeScene refinePlaySourceBoundary(
            CreativeScene scene,
            List<SourceDialogueWord> sortedWords
    ) {
        if (scene == null
                || !"PLAY_SOURCE".equals(scene.type())
                || scene.sourceStartTimeSeconds() == null
                || scene.sourceEndTimeSeconds() == null
                || scene.sourceEndTimeSeconds() <= scene.sourceStartTimeSeconds()) {
            return scene;
        }

        final double maxBoundaryExtensionSeconds = 6.0;
        final double maxConnectedWordGapSeconds = 1.0;
        double originalStart = scene.sourceStartTimeSeconds();
        double originalEnd = scene.sourceEndTimeSeconds();

        int firstOverlap = -1;
        int lastOverlap = -1;
        for (int index = 0; index < sortedWords.size(); index++) {
            SourceDialogueWord word = sortedWords.get(index);
            if (word.endTimeSeconds() > originalStart
                    && word.startTimeSeconds() < originalEnd) {
                if (firstOverlap < 0) {
                    firstOverlap = index;
                }
                lastOverlap = index;
            }
        }

        if (firstOverlap < 0) {
            return scene;
        }

        double refinedStart = Math.min(
                originalStart,
                Math.max(
                        originalStart - maxBoundaryExtensionSeconds,
                        sortedWords.get(firstOverlap).startTimeSeconds()
                )
        );
        double refinedEnd = Math.max(
                originalEnd,
                Math.min(
                        originalEnd + maxBoundaryExtensionSeconds,
                        sortedWords.get(lastOverlap).endTimeSeconds()
                )
        );

        int cursor = firstOverlap - 1;
        int nextIndex = firstOverlap;
        while (cursor >= 0) {
            SourceDialogueWord previous = sortedWords.get(cursor);
            SourceDialogueWord next = sortedWords.get(nextIndex);
            double gap = Math.max(0.0, next.startTimeSeconds() - previous.endTimeSeconds());
            if (gap > maxConnectedWordGapSeconds
                    || previous.endTimeSeconds() < originalStart - maxBoundaryExtensionSeconds) {
                break;
            }
            refinedStart = Math.min(
                    refinedStart,
                    Math.max(
                            originalStart - maxBoundaryExtensionSeconds,
                            previous.startTimeSeconds()
                    )
            );
            nextIndex = cursor;
            cursor--;
        }

        cursor = lastOverlap + 1;
        int previousIndex = lastOverlap;
        while (cursor < sortedWords.size()) {
            SourceDialogueWord previous = sortedWords.get(previousIndex);
            SourceDialogueWord next = sortedWords.get(cursor);
            double gap = Math.max(0.0, next.startTimeSeconds() - previous.endTimeSeconds());
            if (gap > maxConnectedWordGapSeconds
                    || next.startTimeSeconds() > originalEnd + maxBoundaryExtensionSeconds) {
                break;
            }
            refinedEnd = Math.max(
                    refinedEnd,
                    Math.min(
                            originalEnd + maxBoundaryExtensionSeconds,
                            next.endTimeSeconds()
                    )
            );
            previousIndex = cursor;
            cursor++;
        }

        refinedStart = roundMillis(refinedStart);
        refinedEnd = roundMillis(refinedEnd);

        if (Math.abs(refinedStart - originalStart) < 0.001
                && Math.abs(refinedEnd - originalEnd) < 0.001) {
            return scene;
        }

        return scene.withResolvedSourceTiming(
                refinedStart,
                refinedEnd,
                scene.freezeTimeSeconds()
        );
    }

    List<SourceDialogueWord> selectSourceDialogueWords(
            List<SourceDialogueWord> episodeWords,
            List<CreativeScene> scenes
    ) {
        if (episodeWords == null || episodeWords.isEmpty()
                || scenes == null || scenes.isEmpty()) {
            return List.of();
        }

        List<SourceDialogueWord> selected = episodeWords.stream()
                .filter(word -> scenes.stream().anyMatch(scene ->
                        scene != null
                                && "PLAY_SOURCE".equals(scene.type())
                                && scene.sourceStartTimeSeconds() != null
                                && scene.sourceEndTimeSeconds() != null
                                && word.endTimeSeconds() > scene.sourceStartTimeSeconds()
                                && word.startTimeSeconds() < scene.sourceEndTimeSeconds()
                ))
                .sorted(Comparator
                        .comparingDouble(SourceDialogueWord::startTimeSeconds)
                        .thenComparingDouble(SourceDialogueWord::endTimeSeconds))
                .toList();

        List<SourceDialogueWord> reindexed = new ArrayList<>(selected.size());
        for (int index = 0; index < selected.size(); index++) {
            SourceDialogueWord word = selected.get(index);
            reindexed.add(new SourceDialogueWord(
                    index,
                    word.text(),
                    word.startTimeSeconds(),
                    word.endTimeSeconds(),
                    word.confidence()
            ));
        }
        return List.copyOf(reindexed);
    }

    private double roundMillis(double value) {
        return Math.round(value * 1000.0) / 1000.0;
    }

    private boolean isBlank(
            String value
    ) {

        return value == null
                || value.isBlank();
    }
}
