package com.yatharth.contentplatform.source.anime.workflow;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

class AnimeEpisodeWorkflowServiceTests {

    @Test
    void startsNewEpisodeAtQueuedAudioPreprocessingStage() {
        AnimeEpisodeWorkflowRepository workflowRepository =
                mock(AnimeEpisodeWorkflowRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(91L);
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        when(sourceContentRepository.findById(91L))
                .thenReturn(Optional.of(sourceContent));
        when(workflowRepository.findBySourceContentId(91L))
                .thenReturn(Optional.empty());
        when(workflowRepository.saveAndFlush(any(AnimeEpisodeWorkflow.class)))
                .thenAnswer(invocation -> {
                    AnimeEpisodeWorkflow workflow = invocation.getArgument(0);
                    workflow.setId(11L);
                    workflow.onCreate();
                    return workflow;
                });

        AnimeEpisodeWorkflowService service =
                new AnimeEpisodeWorkflowService(
                        workflowRepository,
                        sourceContentRepository,
                        properties(),
                        new ObjectMapper()
                );

        AnimeEpisodeWorkflowResponse response = service.start(91L);

        assertThat(response.sourceContentId()).isEqualTo(91L);
        assertThat(response.status()).isEqualTo(AnimeEpisodeWorkflowStatus.QUEUED);
        assertThat(response.stage()).isEqualTo(AnimeEpisodeWorkflowStage.AUDIO_PREPROCESSING);
        assertThat(response.retryCount()).isZero();
    }

    private AnimeEpisodeWorkflowProperties properties() {
        return new AnimeEpisodeWorkflowProperties(
                8,
                30,
                900,
                5,
                60.0,
                6.0,
                60
        );
    }
}
