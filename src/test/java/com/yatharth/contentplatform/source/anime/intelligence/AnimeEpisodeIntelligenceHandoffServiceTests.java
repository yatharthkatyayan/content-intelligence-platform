package com.yatharth.contentplatform.source.anime.intelligence;

import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowResponse;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeEpisodeIntelligenceHandoffServiceTests {

    @Test
    void submitUsesAuthoritativeLocalFingerprintAndCompletesWorkflow() {
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);
        LocalAnimeMediaClient localAnimeMediaClient =
                mock(LocalAnimeMediaClient.class);
        AnimeEpisodeIntelligenceService intelligenceService =
                mock(AnimeEpisodeIntelligenceService.class);
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);

        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setUrl("local-media:///jjk-s02e01.mkv");

        AnimeEpisodeIntelligenceResult result = result();
        AnimeEpisodeWorkflowResponse expected = mock(AnimeEpisodeWorkflowResponse.class);

        when(intelligenceService.requiresExternalSubmission())
                .thenReturn(true);
        when(sourceContentRepository.findById(86L))
                .thenReturn(Optional.of(sourceContent));
        when(localAnimeMediaClient.inspect("jjk-s02e01.mkv"))
                .thenReturn(new LocalAnimeMediaClient.Inspection(
                        "jjk-s02e01.mkv",
                        1440.0,
                        1920,
                        1080,
                        "24000/1001",
                        "fingerprint-jjk",
                        "whisperx-v1",
                        List.of()
                ));
        when(workflowService.completeExternalEpisodeIntelligence(86L))
                .thenReturn(expected);

        AnimeEpisodeIntelligenceHandoffService service =
                new AnimeEpisodeIntelligenceHandoffService(
                        sourceContentRepository,
                        localAnimeMediaClient,
                        intelligenceService,
                        workflowService
                );

        AnimeEpisodeWorkflowResponse actual = service.submit(86L, result);

        assertThat(actual).isSameAs(expected);
        verify(workflowService).assertWaitingForEpisodeIntelligence(86L);
        verify(intelligenceService).importExternal(
                sourceContent,
                "fingerprint-jjk",
                1440.0,
                result
        );
        verify(workflowService).completeExternalEpisodeIntelligence(86L);
    }

    private AnimeEpisodeIntelligenceResult result() {
        return new AnimeEpisodeIntelligenceResult(
                "Episode summary",
                List.of(
                        new AnimeEpisodeIntelligenceResult.StoryBeat(
                                10.0,
                                20.0,
                                "SETUP",
                                "Story setup",
                                0.8
                        )
                ),
                List.of(
                        new AnimeEpisodeIntelligenceResult.CandidateStory(
                                "Candidate",
                                10.0,
                                30.0,
                                "Candidate story",
                                "Strong hook",
                                0.9,
                                List.of(
                                        new AnimeEpisodeIntelligenceResult.SourceAnchor(
                                                15.0,
                                                20.0,
                                                "REVEAL",
                                                "Important reveal",
                                                true,
                                                true
                                        )
                                )
                        )
                ),
                List.of(
                        new AnimeEpisodeIntelligenceResult.ProtectedMoment(
                                15.0,
                                20.0,
                                "DIALOGUE_REVEAL",
                                "Important reveal",
                                true
                        )
                )
        );
    }
}

