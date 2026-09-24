package com.yatharth.contentplatform.content.generation.service;

import com.yatharth.contentplatform.content.generation.script.NarrationBeat;
import com.yatharth.contentplatform.content.generation.script.NarrationScript;
import com.yatharth.contentplatform.content.generation.story.StoryBrief;
import com.yatharth.contentplatform.content.generation.visual.VisualBeat;
import com.yatharth.contentplatform.content.generation.visual.VisualBeatPlan;
import com.yatharth.contentplatform.content.moment.creative.CreativeFramingMode;
import com.yatharth.contentplatform.content.moment.creative.CreativeImageMotion;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.creative.CreativeVisual;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

@Component
public class ShortCreativeRenderRequestBuilder {

    private static final String IMAGE_FRAMING_POLICY =
            "COVER_CROP";

    public CreativeRenderRequest build(
            StoryBrief storyBrief,
            NarrationScript narrationScript,
            VisualBeatPlan visualBeatPlan
    ) {

        validateInput(
                storyBrief,
                narrationScript,
                visualBeatPlan
        );

        List<CreativeScene> scenes =
                new ArrayList<>();

        for (int index = 0;
             index < visualBeatPlan.beats().size();
             index++) {

            VisualBeat visualBeat =
                    visualBeatPlan.beats()
                            .get(index);

            NarrationBeat narrationBeat =
                    narrationScript.beats()
                            .get(index);

            boolean ending =
                    "ENDING".equalsIgnoreCase(
                            narrationBeat.role()
                    );

            CreativeScene scene =
                    buildScene(
                            narrationBeat,
                            visualBeat,
                            ending
                    );

            scenes.add(scene);
        }

        return new CreativeRenderRequest(
                null,
                scenes,
                buildOutputName(
                        narrationScript.title()
                ),
                IMAGE_FRAMING_POLICY,
                "FIT_BLUR",
                "30"
        );
    }

    private CreativeScene buildScene(
            NarrationBeat narrationBeat,
            VisualBeat visualBeat,
            boolean ending
    ) {

        String sceneType =
                ending
                        ? "END"
                        : "NARRATION";

        String captionStyle =
                resolveCaptionStyle(
                        narrationBeat
                );

        int plannedDurationSeconds =
                Math.max(
                        1,
                        (int) Math.ceil(
                                narrationBeat
                                        .estimatedDurationSeconds()
                        )
                );

        CreativeVisual visual =
                CreativeVisual.image(
                        visualBeat.selectedImageUrl(),
                        CreativeFramingMode.COVER_CROP,
                        resolveMotion(
                                narrationBeat.order()
                        )
                );

        return new CreativeScene(
                narrationBeat.order(),
                sceneType,
                plannedDurationSeconds,

                null,
                null,
                "NONE",
                narrationBeat.text(),
                narrationBeat.text(),
                false,
                captionStyle,

                null,
                null,

                null,
                null,

                null,
                null,

                null,

                null,
                null,
                null,

                visual
        );
    }

    private String resolveCaptionStyle(
            NarrationBeat narrationBeat
    ) {

        String role =
                narrationBeat.role()
                        .toUpperCase(Locale.ROOT);

        return switch (role) {

            case "HOOK" ->
                    "QUESTION";

            case "REVEAL",
                 "PAYOFF",
                 "ENDING" ->
                    "EMPHASIS";

            default ->
                    "NORMAL";
        };
    }

    private CreativeImageMotion resolveMotion(
            int order
    ) {

        return switch ((order - 1) % 5) {

            case 0 ->
                    CreativeImageMotion.ZOOM_IN;

            case 1 ->
                    CreativeImageMotion.PAN_RIGHT;

            case 2 ->
                    CreativeImageMotion.ZOOM_OUT;

            case 3 ->
                    CreativeImageMotion.PAN_LEFT;

            default ->
                    CreativeImageMotion.ZOOM_IN;
        };
    }

    private String buildOutputName(
            String title
    ) {

        String slug =
                slugify(title);

        return "v15-"
                + slug
                + "-"
                + System.currentTimeMillis()
                + ".mp4";
    }

    private String slugify(
            String value
    ) {

        if (value == null
                || value.isBlank()) {

            return "generated-short";
        }

        String normalized =
                value
                        .toLowerCase(Locale.ROOT)
                        .replaceAll(
                                "[^a-z0-9]+",
                                "-"
                        )
                        .replaceAll(
                                "^-+|-+$",
                                ""
                        );

        if (normalized.isBlank()) {
            return "generated-short";
        }

        if (normalized.length() > 50) {
            normalized =
                    normalized.substring(
                            0,
                            50
                    );
        }

        return normalized;
    }

    private void validateInput(
            StoryBrief storyBrief,
            NarrationScript narrationScript,
            VisualBeatPlan visualBeatPlan
    ) {

        if (storyBrief == null) {
            throw new IllegalArgumentException(
                    "Story brief is required"
            );
        }

        if (narrationScript == null
                || narrationScript.beats() == null
                || narrationScript.beats().isEmpty()) {

            throw new IllegalArgumentException(
                    "Narration script is required"
            );
        }

        if (visualBeatPlan == null
                || visualBeatPlan.beats() == null
                || visualBeatPlan.beats().isEmpty()) {

            throw new IllegalArgumentException(
                    "Visual beat plan is required"
            );
        }

        if (narrationScript.beats().size()
                != visualBeatPlan.beats().size()) {

            throw new IllegalArgumentException(
                    "Narration and visual beat counts must match"
            );
        }
    }
}
