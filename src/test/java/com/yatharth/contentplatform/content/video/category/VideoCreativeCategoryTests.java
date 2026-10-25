package com.yatharth.contentplatform.content.video.category;

import com.yatharth.contentplatform.channel.entity.ContentType;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobType;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class VideoCreativeCategoryTests {

    @Test
    void multilevelMultilayerHasStableIndependentCreativeIdentity() {
        VideoCreativeCategory category = VideoCreativeCategory.MULTILEVEL_MULTILAYER_VIDEO;
        assertThat(category.name()).isEqualTo("MULTILEVEL_MULTILAYER_VIDEO");
        assertThat(category.slug()).isEqualTo("multilevel-multilayer-video");
        assertThat(category.displayName()).isEqualTo("Multilevel / Multilayer Video");

        // Long-form / short-form is an orthogonal distribution choice.
        assertThat(ContentType.valueOf("LONG_FORM")).isNotNull();
        assertThat(ContentType.valueOf("SHORT")).isNotNull();
        // This creative category is not another media processing queue state.
        assertThat(MediaProcessingJobType.valueOf("CREATIVE_RENDER")).isNotNull();
    }
}
