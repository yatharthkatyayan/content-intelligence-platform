package com.yatharth.contentplatform.content.video.category;

/**
 * Editorial/creative format classification, independent of channel ContentType
 * (SHORT vs LONG_FORM) and media worker job lifecycle type.
 *
 * Registering a category here does not automatically queue, render or publish it.
 * See docs/MULTILEVEL_MULTILAYER_VIDEO_CATEGORY.md for the production contract.
 */
public enum VideoCreativeCategory {

    MULTILEVEL_MULTILAYER_VIDEO("multilevel-multilayer-video", "Multilevel / Multilayer Video");

    private final String slug;
    private final String displayName;

    VideoCreativeCategory(String slug, String displayName) {
        this.slug = slug;
        this.displayName = displayName;
    }

    public String slug() {
        return slug;
    }

    public String displayName() {
        return displayName;
    }
}
