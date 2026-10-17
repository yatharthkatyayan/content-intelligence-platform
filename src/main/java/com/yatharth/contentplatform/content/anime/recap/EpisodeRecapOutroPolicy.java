package com.yatharth.contentplatform.content.anime.recap;

/** Closing voiceover and identical caption text for a sequential narrated Short. */
public final class EpisodeRecapOutroPolicy {
    private EpisodeRecapOutroPolicy() {}

    public static String outroNarration(int partNumber, int totalParts, boolean nextPartConfirmedLive) {
        if (totalParts < 2 || partNumber < 1 || partNumber > totalParts) {
            throw new IllegalArgumentException("Invalid recap part index");
        }
        if (partNumber == totalParts) {
            return "Want more Jujutsu Kaisen stories? Explore the channel.";
        }
        if (nextPartConfirmedLive) {
            return "Part " + (partNumber + 1) + " is on the channel. Go watch what happens next.";
        }
        return "Look for Part " + (partNumber + 1) + " on the channel. Follow for the next chapter.";
    }
}
