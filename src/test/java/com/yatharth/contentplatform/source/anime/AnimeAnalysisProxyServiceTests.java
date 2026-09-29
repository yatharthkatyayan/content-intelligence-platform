package com.yatharth.contentplatform.source.anime;

import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.dto.AnimeAnalysisProxyResponse;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeAnalysisProxyServiceTests {

    private final SourceContentRepository sourceContentRepository = mock(
            SourceContentRepository.class
    );
    private final AnimeAnalysisProxyMediaClient mediaClient = mock(
            AnimeAnalysisProxyMediaClient.class
    );
    private final AnimeAnalysisProxyService service = new AnimeAnalysisProxyService(
            sourceContentRepository,
            mediaClient
    );

    @Test
    void createsProxyForLocalAnimeSourceContent() {
        SourceContent content = new SourceContent();
        content.setId(85L);
        content.setTitle("Bleach - Episode 1");
        content.setUrl(
                "local-media:///" + URLEncoder.encode(
                        "Bleach/Episode 1.mkv",
                        StandardCharsets.UTF_8
                ).replace("+", "%20")
        );
        when(sourceContentRepository.findById(85L)).thenReturn(
                Optional.of(content)
        );
        when(mediaClient.create("Bleach/Episode 1.mkv")).thenReturn(
                new AnimeAnalysisProxyMediaClient.AnalysisProxy(
                        "Bleach/Episode 1.mkv",
                        "source-fingerprint",
                        "proxy-config-fingerprint",
                        "anime-analysis-source-proxy.mp4",
                        "/app/analysis-proxy/anime-analysis-source-proxy.mp4",
                        1440.25,
                        854,
                        480,
                        125_000_000L,
                        false
                )
        );

        AnimeAnalysisProxyResponse response = service.create(85L);

        assertEquals(85L, response.sourceContentId());
        assertEquals("anime-analysis-source-proxy.mp4", response.proxyFileName());
        assertEquals(480, response.height());
        assertEquals(125_000_000L, response.sizeBytes());
        assertTrue(!response.reusedExisting());
        verify(mediaClient).create("Bleach/Episode 1.mkv");
    }

    @Test
    void rejectsNonLocalSourceUrl() {
        SourceContent content = new SourceContent();
        content.setId(85L);
        content.setUrl("https://youtube.com/watch?v=test");
        when(sourceContentRepository.findById(85L)).thenReturn(
                Optional.of(content)
        );

        IllegalStateException exception = assertThrows(
                IllegalStateException.class,
                () -> service.create(85L)
        );

        assertTrue(exception.getMessage().contains("local-media:///"));
    }

    @Test
    void rejectsMissingSourceContent() {
        when(sourceContentRepository.findById(999L)).thenReturn(
                Optional.empty()
        );

        assertThrows(
                ResourceNotFoundException.class,
                () -> service.create(999L)
        );
    }
}

