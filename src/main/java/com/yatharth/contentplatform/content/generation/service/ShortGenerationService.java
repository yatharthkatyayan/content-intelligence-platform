package com.yatharth.contentplatform.content.generation.service;

import com.yatharth.contentplatform.content.generation.dto.ShortGenerationRequest;
import com.yatharth.contentplatform.content.generation.script.NarrationScript;
import com.yatharth.contentplatform.content.generation.script.StoryNarrationGenerator;
import com.yatharth.contentplatform.content.generation.story.ProvidedImageAsset;
import com.yatharth.contentplatform.content.generation.story.StoryBrief;
import com.yatharth.contentplatform.content.generation.story.StoryFact;
import com.yatharth.contentplatform.content.generation.story.StoryInputMode;
import com.yatharth.contentplatform.content.generation.visual.VisualBeatPlan;
import com.yatharth.contentplatform.content.generation.visual.VisualBeatPlanner;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.video.media.MediaWorkerClient;
import com.yatharth.contentplatform.content.video.media.MediaWorkerResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Objects;
import java.util.Set;
import java.util.stream.IntStream;

@Slf4j
@Service
@RequiredArgsConstructor
public class ShortGenerationService {

    private static final int DEFAULT_DURATION_SECONDS = 30;
    private static final int MAX_DURATION_SECONDS = 90;

    private final StoryNarrationGenerator storyNarrationGenerator;
    private final VisualBeatPlanner visualBeatPlanner;
    private final ShortCreativeRenderRequestBuilder shortCreativeRenderRequestBuilder;
    private final MediaWorkerClient mediaWorkerClient;

    /**
     * Generates the full creative render request without actually
     * sending it to the media worker.
     *
     * Useful for inspection/debugging.
     */
    public CreativeRenderRequest generateRenderRequest(
            ShortGenerationRequest request
    ) {

        long startedAt =
                System.currentTimeMillis();

        log.info(
                "[SHORT-GEN] Starting render-request generation. "
                        + "mode={}, title={}, targetDurationSeconds={}",
                request != null
                        ? request.inputMode()
                        : null,
                request != null
                        ? request.title()
                        : null,
                request != null
                        ? request.targetDurationSeconds()
                        : null
        );

        StoryBrief storyBrief =
                toStoryBrief(
                        request
                );

        log.info(
                "[SHORT-GEN] StoryBrief ready. "
                        + "mode={}, facts={}, images={}, targetDurationSeconds={}",
                storyBrief.inputMode(),
                storyBrief.facts().size(),
                storyBrief.images().size(),
                storyBrief.targetDurationSeconds()
        );

        log.info(
                "[SHORT-GEN] Generating narration..."
        );

        NarrationScript narrationScript =
                storyNarrationGenerator.generate(
                        storyBrief
                );

        log.info(
                "[SHORT-GEN] Narration generated. "
                        + "title={}, beats={}, estimatedDurationSeconds={}",
                narrationScript.title(),
                narrationScript.beats().size(),
                narrationScript.estimatedDurationSeconds()
        );

        log.info(
                "[SHORT-GEN] Planning and assigning visuals..."
        );

        VisualBeatPlan visualBeatPlan =
                visualBeatPlanner.plan(
                        storyBrief,
                        narrationScript
                );

        log.info(
                "[SHORT-GEN] Visual plan generated. beats={}",
                visualBeatPlan.beats().size()
        );

        visualBeatPlan
                .beats()
                .forEach(beat ->
                        log.info(
                                "[SHORT-GEN] Visual beat {} -> assetId={}, intent={}",
                                beat.order(),
                                beat.selectedImageAssetId(),
                                beat.visualIntent()
                        )
                );

        log.info(
                "[SHORT-GEN] Building CreativeRenderRequest..."
        );

        CreativeRenderRequest renderRequest =
                shortCreativeRenderRequestBuilder.build(
                        storyBrief,
                        narrationScript,
                        visualBeatPlan
                );

        long elapsedMillis =
                System.currentTimeMillis()
                        - startedAt;

        log.info(
                "[SHORT-GEN] CreativeRenderRequest ready. "
                        + "outputName={}, scenes={}, framingPolicy={}, elapsedMs={}",
                renderRequest.outputName(),
                renderRequest.scenes().size(),
                renderRequest.imageFramingPolicy(),
                elapsedMillis
        );

        return renderRequest;
    }

    /**
     * Full synchronous V1.5 flow:
     *
     * ShortGenerationRequest
     * -> AI narration
     * -> visual planning
     * -> CreativeRenderRequest
     * -> media worker
     * -> final MP4
     */
    public MediaWorkerResponse generateAndRender(
            ShortGenerationRequest request
    ) {

        long startedAt =
                System.currentTimeMillis();

        log.info(
                "[SHORT-GEN] Full Short generation started."
        );

        CreativeRenderRequest renderRequest =
                generateRenderRequest(
                        request
                );

        log.info(
                "[SHORT-GEN] Submitting render request to media worker. "
                        + "outputName={}, scenes={}",
                renderRequest.outputName(),
                renderRequest.scenes().size()
        );

        MediaWorkerResponse response =
                mediaWorkerClient.renderCreative(
                        renderRequest
                );

        long elapsedMillis =
                System.currentTimeMillis()
                        - startedAt;

        log.info(
                "[SHORT-GEN] Short generation completed. "
                        + "filePath={}, durationSeconds={}, totalElapsedMs={}",
                response.filePath(),
                response.durationSeconds(),
                elapsedMillis
        );

        return response;
    }

    private StoryBrief toStoryBrief(
            ShortGenerationRequest request
    ) {

        if (request == null) {

            throw new IllegalArgumentException(
                    "Short generation request is required"
            );
        }

        StoryInputMode inputMode =
                parseInputMode(
                        request.inputMode()
                );

        List<StoryFact> facts =
                toFacts(
                        request.facts()
                );

        List<ProvidedImageAsset> images =
                toImages(
                        request.images()
                );

        int targetDuration =
                request.targetDurationSeconds() == null
                        ? DEFAULT_DURATION_SECONDS
                        : request.targetDurationSeconds();

        validateInput(
                inputMode,
                request,
                facts,
                images,
                targetDuration
        );

        return new StoryBrief(
                inputMode,
                normalize(
                        request.title()
                ),
                normalize(
                        request.topic()
                ),
                normalize(
                        request.goal()
                ),
                normalize(
                        request.audience()
                ),
                targetDuration,
                normalize(
                        request.script()
                ),
                facts,
                images
        );
    }

    private StoryInputMode parseInputMode(
            String inputMode
    ) {

        if (inputMode == null
                || inputMode.isBlank()) {

            throw new IllegalArgumentException(
                    "inputMode is required"
            );
        }

        try {

            return StoryInputMode.valueOf(
                    inputMode
                            .trim()
                            .toUpperCase(
                                    Locale.ROOT
                            )
            );

        } catch (IllegalArgumentException exception) {

            throw new IllegalArgumentException(
                    "Unsupported inputMode: "
                            + inputMode
                            + ". Supported values are FACTS_FIRST, SCRIPT_FIRST, IMAGE_FIRST."
            );
        }
    }

    private List<StoryFact> toFacts(
            List<String> rawFacts
    ) {

        if (rawFacts == null
                || rawFacts.isEmpty()) {

            return List.of();
        }

        return IntStream
                .range(
                        0,
                        rawFacts.size()
                )
                .mapToObj(index -> {

                    String text =
                            normalize(
                                    rawFacts.get(
                                            index
                                    )
                            );

                    if (text == null) {
                        return null;
                    }

                    return new StoryFact(
                            index + 1,
                            text
                    );
                })
                .filter(
                        Objects::nonNull
                )
                .toList();
    }

    private List<ProvidedImageAsset> toImages(
            List<ShortGenerationRequest.ImageAssetRequest> rawImages
    ) {

        if (rawImages == null
                || rawImages.isEmpty()) {

            return List.of();
        }

        return rawImages.stream()
                .filter(
                        Objects::nonNull
                )
                .map(image ->
                        new ProvidedImageAsset(
                                normalize(
                                        image.assetId()
                                ),
                                normalize(
                                        image.url()
                                ),
                                normalize(
                                        image.description()
                                )
                        )
                )
                .toList();
    }

    private void validateInput(
            StoryInputMode inputMode,
            ShortGenerationRequest request,
            List<StoryFact> facts,
            List<ProvidedImageAsset> images,
            int targetDuration
    ) {

        if (targetDuration <= 0
                || targetDuration > MAX_DURATION_SECONDS) {

            throw new IllegalArgumentException(
                    "targetDurationSeconds must be between 1 and "
                            + MAX_DURATION_SECONDS
            );
        }

        switch (inputMode) {

            case FACTS_FIRST -> {

                boolean hasFacts =
                        !facts.isEmpty();

                boolean hasTopic =
                        hasText(
                                request.topic()
                        );

                if (!hasFacts
                        && !hasTopic) {

                    throw new IllegalArgumentException(
                            "FACTS_FIRST requires at least a topic or one fact"
                    );
                }
            }

            case SCRIPT_FIRST -> {

                if (!hasText(
                        request.script()
                )) {

                    throw new IllegalArgumentException(
                            "SCRIPT_FIRST requires script"
                    );
                }
            }

            case IMAGE_FIRST -> {

                if (images.isEmpty()) {

                    throw new IllegalArgumentException(
                            "IMAGE_FIRST requires at least one image"
                    );
                }
            }
        }

        /*
         * Automatic asset discovery is not wired yet.
         *
         * Until then every request needs at least one
         * explicitly supplied image.
         */


        Set<String> assetIds =
                new HashSet<>();

        for (ProvidedImageAsset image :
                images) {

            if (image == null) {

                throw new IllegalArgumentException(
                        "Image cannot be null"
                );
            }

            if (!hasText(
                    image.assetId()
            )) {

                throw new IllegalArgumentException(
                        "Every image requires assetId"
                );
            }

            if (!assetIds.add(
                    image.assetId()
            )) {

                throw new IllegalArgumentException(
                        "Duplicate image assetId: "
                                + image.assetId()
                );
            }

            if (!hasText(
                    image.url()
            )) {

                throw new IllegalArgumentException(
                        "Every image requires url"
                );
            }

            if (!hasText(
                    image.description()
            )) {

                throw new IllegalArgumentException(
                        "Every image requires description"
                );
            }
        }
    }

    private boolean hasText(
            String value
    ) {

        return value != null
                && !value.isBlank();
    }

    private String normalize(
            String value
    ) {

        if (value == null) {
            return null;
        }

        String normalized =
                value.trim();

        return normalized.isEmpty()
                ? null
                : normalized;
    }
}