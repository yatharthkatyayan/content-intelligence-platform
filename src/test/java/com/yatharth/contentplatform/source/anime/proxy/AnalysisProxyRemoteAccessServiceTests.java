package com.yatharth.contentplatform.source.anime.proxy;

import org.junit.jupiter.api.Test;
import static org.assertj.core.api.Assertions.assertThat;

class AnalysisProxyRemoteAccessServiceTests {
    @Test
    void defaultsAndCapsRemoteRetentionAtFourDays() {
        assertThat(AnalysisProxyRemoteAccessService.boundedRetentionHours(0)).isEqualTo(96);
        assertThat(AnalysisProxyRemoteAccessService.boundedRetentionHours(72)).isEqualTo(72);
        assertThat(AnalysisProxyRemoteAccessService.boundedRetentionHours(96)).isEqualTo(96);
        assertThat(AnalysisProxyRemoteAccessService.boundedRetentionHours(120)).isEqualTo(96);
    }
}
