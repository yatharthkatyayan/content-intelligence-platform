package com.yatharth.contentplatform.content.generation.visual.quality;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.ai.AiImageInput;
import com.yatharth.contentplatform.content.generation.script.NarrationBeat;
import com.yatharth.contentplatform.content.generation.script.NarrationScript;
import com.yatharth.contentplatform.content.generation.story.StoryBrief;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.stream.Collectors;

@Slf4j
@Component
@RequiredArgsConstructor
public class AIVisualAssetQualityEvaluator
        implements VisualAssetQualityEvaluator {

    private static final int MAX_IMAGES_PER_AI_REQUEST = 8;
    private static final int MAX_IMAGE_BYTES = 5 * 1024 * 1024;
    private static final Duration CONNECT_TIMEOUT = Duration.ofSeconds(10);
    private static final Duration REQUEST_TIMEOUT = Duration.ofSeconds(20);

    private final AiClient aiClient;
    private final ObjectMapper objectMapper;

    private final HttpClient httpClient =
            HttpClient.newBuilder()
                    .connectTimeout(CONNECT_TIMEOUT)
                    .followRedirects(HttpClient.Redirect.NORMAL)
                    .build();

    @Override
    public Map<String, VisualAssetEvaluation> evaluate(
            StoryBrief storyBrief,
            NarrationScript narrationScript,
            List<VisualAssetReviewInput> assets
    ) {

        if (assets == null || assets.isEmpty()) {
            return Map.of();
        }

        Map<String, VisualAssetReviewInput> uniqueAssets =
                new LinkedHashMap<>();

        for (VisualAssetReviewInput asset : assets) {
            if (asset == null
                    || isBlank(asset.assetId())
                    || isBlank(asset.imageUrl())) {
                continue;
            }

            uniqueAssets.putIfAbsent(
                    asset.assetId(),
                    asset
            );
        }

        if (uniqueAssets.isEmpty()) {
            return Map.of();
        }

        List<VisualAssetReviewInput> unique =
                List.copyOf(uniqueAssets.values());

        Map<String, VisualAssetEvaluation> evaluations =
                new LinkedHashMap<>();

        for (int start = 0;
             start < unique.size();
             start += MAX_IMAGES_PER_AI_REQUEST) {

            int end = Math.min(
                    start + MAX_IMAGES_PER_AI_REQUEST,
                    unique.size()
            );

            evaluateBatch(
                    storyBrief,
                    narrationScript,
                    unique.subList(start, end),
                    evaluations
            );
        }

        return Map.copyOf(evaluations);
    }

    private void evaluateBatch(
            StoryBrief storyBrief,
            NarrationScript narrationScript,
            List<VisualAssetReviewInput> batch,
            Map<String, VisualAssetEvaluation> destination
    ) {

        List<AiImageInput> imageInputs =
                new ArrayList<>();

        List<VisualAssetReviewInput> inspectableAssets =
                new ArrayList<>();

        for (VisualAssetReviewInput asset : batch) {

            Optional<LoadedImage> loadedImage =
                    loadImage(asset);

            if (loadedImage.isEmpty()) {

                destination.put(
                        asset.assetId(),
                        rejectedBecauseImageCouldNotBeInspected(
                                asset.assetId()
                        )
                );

                continue;
            }

            LoadedImage image = loadedImage.get();

            imageInputs.add(
                    new AiImageInput(
                            asset.assetId(),
                            image.mimeType(),
                            Base64.getEncoder()
                                    .encodeToString(
                                            image.bytes()
                                    )
                    )
            );

            inspectableAssets.add(asset);
        }

        if (inspectableAssets.isEmpty()) {
            return;
        }

        String systemPrompt = """
                You are the visual-quality and audience-retention reviewer
                for a short-form vertical video production system.

                You are looking at the ACTUAL candidate images that may be
                used in the video. Do not judge from filenames or metadata
                alone. Inspect each image itself.

                First infer the appropriate viewer experience from the story
                title, topic, goal, audience, and narration. Different stories
                may require different moods.

                For straightforward educational or factual stories, the normal
                preference is clear, trustworthy, pleasant, visually clean,
                natural imagery. Do not reward disturbing, uncanny, invasive,
                grotesque, awkward, or sensational imagery merely because it
                may attract attention.

                For each image:

                1. Describe what is actually visible in observedDescription.

                2. storyFitScore (0-100):
                   Does the image genuinely belong in this story?
                   Wrong animals, unrelated equipment, misleading objects,
                   or generic material with no useful connection should score low.

                3. visualQualityScore (0-100):
                   Judge composition, clarity, subject prominence, cleanliness,
                   crop, visual appeal, and whether the image looks suitable for
                   a polished vertical Short.

                4. moodFitScore (0-100):
                   Does the emotional tone of the image support the intended
                   viewer experience of this story?

                5. retentionPotentialScore (0-100):
                   This is a visual-editor heuristic, not real analytics.
                   Estimate whether the image is immediately understandable,
                   visually interesting, aesthetically strong, and likely to
                   help a viewer continue watching without misleading them.

                6. unsettlingOrOffTone:
                   true when the image feels disturbing, creepy, grotesque,
                   invasive, awkward, or emotionally inappropriate for this story.

                7. approvedForUse:
                   false when any serious problem makes the image unsuitable:
                   - clearly wrong subject
                   - misleading for the story
                   - disturbing or strongly off-tone
                   - very poor visual quality
                   - unusably cluttered or confusing
                   - obvious UI/screenshot/diagram when the story calls for
                     natural visual material
                   - an awkward close-up that is likely to create the wrong
                     emotional response

                A single clean, attractive, story-relevant hero image may be a
                better fallback than a technically related but ugly or confusing
                image. Reusing a strong image is acceptable when alternatives are
                weak.

                Do not invent asset IDs. Return exactly one evaluation for every
                supplied image label.

                Return only JSON.
                """;

        String userPrompt = """
                Evaluate these candidate images for this Short.

                STORY TITLE:
                %s

                TOPIC:
                %s

                GOAL:
                %s

                AUDIENCE:
                %s

                NARRATION:
                %s

                CANDIDATE METADATA:
                %s

                The actual images follow this text. Each image is preceded by
                an IMAGE LABEL containing the exact asset ID.

                Return only JSON.
                """.formatted(
                nullToEmpty(storyBrief.title()),
                nullToEmpty(storyBrief.topic()),
                nullToEmpty(storyBrief.goal()),
                nullToEmpty(storyBrief.audience()),
                formatNarration(narrationScript.beats()),
                formatAssetMetadata(inspectableAssets)
        );

        String response =
                aiClient.generate(
                        new AiGenerationRequest(
                                systemPrompt,
                                userPrompt,
                                buildResponseSchema(),
                                imageInputs
                        )
                );

        try {

            EvaluationResponse parsed =
                    objectMapper.readValue(
                            response,
                            EvaluationResponse.class
                    );

            validateAndStore(
                    inspectableAssets,
                    parsed,
                    destination
            );

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "Failed to parse AI visual asset quality evaluation",
                    exception
            );
        }
    }

    private void validateAndStore(
            List<VisualAssetReviewInput> assets,
            EvaluationResponse response,
            Map<String, VisualAssetEvaluation> destination
    ) {

        if (response == null
                || response.evaluations() == null) {

            throw new IllegalStateException(
                    "AI returned an empty visual asset evaluation response"
            );
        }

        Map<String, VisualAssetEvaluation> byAssetId =
                response.evaluations()
                        .stream()
                        .collect(
                                Collectors.toMap(
                                        VisualAssetEvaluation::assetId,
                                        evaluation -> evaluation,
                                        (first, second) -> first
                                )
                        );

        for (VisualAssetReviewInput asset : assets) {

            VisualAssetEvaluation evaluation =
                    byAssetId.get(asset.assetId());

            if (evaluation == null) {
                throw new IllegalStateException(
                        "AI omitted visual quality evaluation for asset "
                                + asset.assetId()
                );
            }

            VisualAssetEvaluation normalized =
                    new VisualAssetEvaluation(
                            asset.assetId(),
                            nullToEmpty(
                                    evaluation.observedDescription()
                            ),
                            clampScore(
                                    evaluation.storyFitScore()
                            ),
                            clampScore(
                                    evaluation.visualQualityScore()
                            ),
                            clampScore(
                                    evaluation.moodFitScore()
                            ),
                            clampScore(
                                    evaluation.retentionPotentialScore()
                            ),
                            evaluation.unsettlingOrOffTone(),
                            evaluation.approvedForUse(),
                            nullToEmpty(
                                    evaluation.rejectionReason()
                            )
                    );

            destination.put(
                    asset.assetId(),
                    normalized
            );

            log.info(
                    "[VISUAL-QUALITY] assetId={}, approved={}, storyFit={}, quality={}, moodFit={}, retention={}, offTone={}, observed='{}', reason='{}'",
                    normalized.assetId(),
                    normalized.approvedForUse(),
                    Math.round(normalized.storyFitScore()),
                    Math.round(normalized.visualQualityScore()),
                    Math.round(normalized.moodFitScore()),
                    Math.round(normalized.retentionPotentialScore()),
                    normalized.unsettlingOrOffTone(),
                    truncate(normalized.observedDescription(), 120),
                    truncate(normalized.rejectionReason(), 120)
            );
        }
    }

    private Optional<LoadedImage> loadImage(
            VisualAssetReviewInput asset
    ) {

        try {

            HttpRequest request =
                    HttpRequest.newBuilder()
                            .uri(
                                    URI.create(
                                            asset.imageUrl()
                                    )
                            )
                            .timeout(REQUEST_TIMEOUT)
                            .header(
                                    "Accept",
                                    "image/*"
                            )
                            .header(
                                    "User-Agent",
                                    "ContentPlatform/1.0"
                            )
                            .GET()
                            .build();

            HttpResponse<byte[]> response =
                    httpClient.send(
                            request,
                            HttpResponse.BodyHandlers.ofByteArray()
                    );

            if (response.statusCode() < 200
                    || response.statusCode() >= 300) {

                log.warn(
                        "[VISUAL-QUALITY] Could not load image assetId={}, HTTP={}",
                        asset.assetId(),
                        response.statusCode()
                );

                return Optional.empty();
            }

            byte[] bytes = response.body();

            if (bytes == null
                    || bytes.length == 0
                    || bytes.length > MAX_IMAGE_BYTES) {

                log.warn(
                        "[VISUAL-QUALITY] Rejecting image payload assetId={}, bytes={}",
                        asset.assetId(),
                        bytes == null ? 0 : bytes.length
                );

                return Optional.empty();
            }

            String mimeType =
                    detectMimeType(
                            response.headers()
                                    .firstValue("Content-Type")
                                    .orElse(""),
                            asset.imageUrl(),
                            bytes
                    );

            if (mimeType == null) {

                log.warn(
                        "[VISUAL-QUALITY] Unsupported image type assetId={}, url={}",
                        asset.assetId(),
                        asset.imageUrl()
                );

                return Optional.empty();
            }

            return Optional.of(
                    new LoadedImage(
                            mimeType,
                            bytes
                    )
            );

        } catch (Exception exception) {

            log.warn(
                    "[VISUAL-QUALITY] Failed loading image assetId={}, url={}",
                    asset.assetId(),
                    asset.imageUrl(),
                    exception
            );

            return Optional.empty();
        }
    }

    private String detectMimeType(
            String contentType,
            String url,
            byte[] bytes
    ) {

        String normalized =
                contentType == null
                        ? ""
                        : contentType.toLowerCase(Locale.ROOT);

        if (normalized.contains("image/jpeg")) {
            return "image/jpeg";
        }
        if (normalized.contains("image/png")) {
            return "image/png";
        }
        if (normalized.contains("image/webp")) {
            return "image/webp";
        }
        if (normalized.contains("image/gif")) {
            return "image/gif";
        }
        if (normalized.contains("image/bmp")) {
            return "image/bmp";
        }
        if (normalized.contains("image/tiff")) {
            return "image/tiff";
        }

        if (bytes.length >= 3
                && (bytes[0] & 0xFF) == 0xFF
                && (bytes[1] & 0xFF) == 0xD8
                && (bytes[2] & 0xFF) == 0xFF) {
            return "image/jpeg";
        }

        if (bytes.length >= 8
                && (bytes[0] & 0xFF) == 0x89
                && bytes[1] == 0x50
                && bytes[2] == 0x4E
                && bytes[3] == 0x47) {
            return "image/png";
        }

        if (bytes.length >= 12
                && bytes[0] == 'R'
                && bytes[1] == 'I'
                && bytes[2] == 'F'
                && bytes[3] == 'F'
                && bytes[8] == 'W'
                && bytes[9] == 'E'
                && bytes[10] == 'B'
                && bytes[11] == 'P') {
            return "image/webp";
        }

        String lowerUrl =
                url == null
                        ? ""
                        : url.toLowerCase(Locale.ROOT);

        if (lowerUrl.contains(".jpg")
                || lowerUrl.contains(".jpeg")) {
            return "image/jpeg";
        }
        if (lowerUrl.contains(".png")) {
            return "image/png";
        }
        if (lowerUrl.contains(".webp")) {
            return "image/webp";
        }
        if (lowerUrl.contains(".gif")) {
            return "image/gif";
        }

        return null;
    }

    private VisualAssetEvaluation rejectedBecauseImageCouldNotBeInspected(
            String assetId
    ) {
        return new VisualAssetEvaluation(
                assetId,
                "Image could not be loaded for visual inspection.",
                0,
                0,
                0,
                0,
                false,
                false,
                "Image could not be loaded for visual inspection."
        );
    }

    private Map<String, Object> buildResponseSchema() {

        Map<String, Object> evaluationSchema =
                new LinkedHashMap<>();

        evaluationSchema.put(
                "type",
                "object"
        );

        Map<String, Object> properties =
                new LinkedHashMap<>();

        properties.put(
                "assetId",
                Map.of("type", "string")
        );
        properties.put(
                "observedDescription",
                Map.of("type", "string")
        );
        properties.put(
                "storyFitScore",
                scoreSchema()
        );
        properties.put(
                "visualQualityScore",
                scoreSchema()
        );
        properties.put(
                "moodFitScore",
                scoreSchema()
        );
        properties.put(
                "retentionPotentialScore",
                scoreSchema()
        );
        properties.put(
                "unsettlingOrOffTone",
                Map.of("type", "boolean")
        );
        properties.put(
                "approvedForUse",
                Map.of("type", "boolean")
        );
        properties.put(
                "rejectionReason",
                Map.of("type", "string")
        );

        evaluationSchema.put(
                "properties",
                properties
        );

        evaluationSchema.put(
                "required",
                List.of(
                        "assetId",
                        "observedDescription",
                        "storyFitScore",
                        "visualQualityScore",
                        "moodFitScore",
                        "retentionPotentialScore",
                        "unsettlingOrOffTone",
                        "approvedForUse",
                        "rejectionReason"
                )
        );

        return Map.of(
                "type",
                "object",
                "properties",
                Map.of(
                        "evaluations",
                        Map.of(
                                "type",
                                "array",
                                "items",
                                evaluationSchema
                        )
                ),
                "required",
                List.of("evaluations")
        );
    }

    private Map<String, Object> scoreSchema() {
        return Map.of(
                "type",
                "number",
                "minimum",
                0,
                "maximum",
                100
        );
    }

    private String formatNarration(
            List<NarrationBeat> beats
    ) {

        return beats.stream()
                .map(
                        beat ->
                                "Beat %d: %s".formatted(
                                        beat.order(),
                                        beat.text()
                                )
                )
                .collect(
                        Collectors.joining("\n")
                );
    }

    private String formatAssetMetadata(
            List<VisualAssetReviewInput> assets
    ) {

        return assets.stream()
                .map(
                        asset ->
                                """
                                Asset ID: %s
                                Provider: %s
                                Existing metadata description: %s
                                """.formatted(
                                        asset.assetId(),
                                        nullToEmpty(asset.provider()),
                                        nullToEmpty(asset.description())
                                ).trim()
                )
                .collect(
                        Collectors.joining("\n\n")
                );
    }

    private double clampScore(
            double score
    ) {
        return Math.max(
                0,
                Math.min(100, score)
        );
    }

    private boolean isBlank(
            String value
    ) {
        return value == null
                || value.isBlank();
    }

    private String nullToEmpty(
            String value
    ) {
        return value == null
                ? ""
                : value;
    }

    private String truncate(
            String value,
            int maxLength
    ) {
        if (value == null) {
            return "";
        }

        if (value.length() <= maxLength) {
            return value;
        }

        return value.substring(0, maxLength)
                + "...";
    }

    private record LoadedImage(
            String mimeType,
            byte[] bytes
    ) {
    }

    private record EvaluationResponse(
            List<VisualAssetEvaluation> evaluations
    ) {
    }
}
