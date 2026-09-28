package com.yatharth.contentplatform.source.anime;

public enum AnimeShortMode {

    /*
     * Anime Moment Hook
     *
     * Anime is an entertainment-first source and should not be forced into
     * the old 30-60 second short-form duration model.
     *
     * Typical useful range:
     *     60-150 seconds
     *
     * Strong preferred range:
     *     90-150 seconds
     *
     * Hard ceiling:
     *     180 seconds
     *
     * The rendered Moment Hook must never exceed the three-minute ceiling.
     *
     * Generated narration is only part of the final duration. Moving source
     * footage should normally occupy the majority of the timeline when the
     * selected anime material remains engaging.
     */
    MOMENT_HOOK(
            120, // preferred target final duration; not mandatory
            180, // hard maximum final duration

            40,  // preferred natural-speed generated narration budget
            60,  // hard maximum natural-speed narration budget

            2,   // minimum narration blocks
            6,   // maximum narration blocks

            4,   // minimum story beats
            8,   // maximum story beats

            26   // maximum creative scenes before normalization
    ),

    /*
     * Episode Recap remains unchanged until that mode is redesigned
     * separately.
     */
    EPISODE_RECAP(
            145,
            175,

            85,
            110,

            7,
            12,

            6,
            10,

            24
    );

    private final int targetDurationSeconds;
    private final int maximumDurationSeconds;

    private final int narrationTargetDurationSeconds;
    private final int maximumNarrationDurationSeconds;

    private final int minimumNarrationBlocks;
    private final int maximumNarrationBlocks;

    private final int minimumStoryBeats;
    private final int maximumStoryBeats;

    private final int maximumScenes;

    AnimeShortMode(
            int targetDurationSeconds,
            int maximumDurationSeconds,
            int narrationTargetDurationSeconds,
            int maximumNarrationDurationSeconds,
            int minimumNarrationBlocks,
            int maximumNarrationBlocks,
            int minimumStoryBeats,
            int maximumStoryBeats,
            int maximumScenes
    ) {
        this.targetDurationSeconds =
                targetDurationSeconds;

        this.maximumDurationSeconds =
                maximumDurationSeconds;

        this.narrationTargetDurationSeconds =
                narrationTargetDurationSeconds;

        this.maximumNarrationDurationSeconds =
                maximumNarrationDurationSeconds;

        this.minimumNarrationBlocks =
                minimumNarrationBlocks;

        this.maximumNarrationBlocks =
                maximumNarrationBlocks;

        this.minimumStoryBeats =
                minimumStoryBeats;

        this.maximumStoryBeats =
                maximumStoryBeats;

        this.maximumScenes =
                maximumScenes;
    }

    public int targetDurationSeconds() {
        return targetDurationSeconds;
    }

    public int maximumDurationSeconds() {
        return maximumDurationSeconds;
    }

    public int narrationTargetDurationSeconds() {
        return narrationTargetDurationSeconds;
    }

    public int maximumNarrationDurationSeconds() {
        return maximumNarrationDurationSeconds;
    }

    public int minimumNarrationBlocks() {
        return minimumNarrationBlocks;
    }

    public int maximumNarrationBlocks() {
        return maximumNarrationBlocks;
    }

    public int minimumStoryBeats() {
        return minimumStoryBeats;
    }

    public int maximumStoryBeats() {
        return maximumStoryBeats;
    }

    public int maximumScenes() {
        return maximumScenes;
    }
}
