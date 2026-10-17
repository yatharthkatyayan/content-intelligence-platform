package com.yatharth.contentplatform.content.anime.recap;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationResponse;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.*;

class EpisodeRecapSeriesServiceTests {
    private static final String FINGERPRINT = "source119-fingerprint";
    private final EpisodeRecapSeriesRepository seriesRepository = mock(EpisodeRecapSeriesRepository.class);
    private final EpisodeRecapPartRepository partRepository = mock(EpisodeRecapPartRepository.class);
    private final SourceContentRepository sourceRepository = mock(SourceContentRepository.class);
    private final AnimeDubTranscriptVerificationService transcriptService =
            mock(AnimeDubTranscriptVerificationService.class);
    private final List<EpisodeRecapPartEntity> storedParts = new ArrayList<>();
    private EpisodeRecapSeriesService service;

    @BeforeEach
    void setUp() {
        service = new EpisodeRecapSeriesService(seriesRepository, partRepository,
                sourceRepository, transcriptService, new ObjectMapper());
        AnimeDubTranscriptVerificationResponse ready = mock(AnimeDubTranscriptVerificationResponse.class);
        when(ready.sourceFingerprint()).thenReturn(FINGERPRINT);
        when(transcriptService.getReady(119L)).thenReturn(ready);
        SourceContent source = new SourceContent();
        source.setId(119L);
        source.setDurationSeconds(1710);
        when(sourceRepository.findByIdForUpdate(119L)).thenReturn(Optional.of(source));
        when(seriesRepository.saveAndFlush(any())).thenAnswer(call -> {
            EpisodeRecapSeriesEntity series = call.getArgument(0);
            series.setId(51L);
            return series;
        });
        when(partRepository.save(any())).thenAnswer(call -> {
            EpisodeRecapPartEntity part = call.getArgument(0);
            part.setId((long) (storedParts.size() + 1));
            storedParts.add(part);
            return part;
        });
        when(partRepository.findBySeriesIdOrderByPartNumberAsc(51L))
                .thenAnswer(call -> List.copyOf(storedParts));
    }

    @Test
    void registersPersistentChronologicalCoverageWithHonestCtaAndFinale() {
        EpisodeRecapSeriesResponse result = service.register(119L, valid());

        assertThat(result.totalParts()).isEqualTo(3);
        assertThat(result.status()).isEqualTo("DRAFT");
        assertThat(result.parts()).extracting(EpisodeRecapSeriesResponse.Part::partNumber)
                .containsExactly(1, 2, 3);
        assertThat(result.parts().getFirst().outroNarration()).contains("Part 2");
        assertThat(result.parts().getFirst().outroNarration()).contains("Follow");
        assertThat(result.parts().getFirst().outroCaptionText())
                .isEqualTo(result.parts().getFirst().outroNarration());
        assertThat(result.parts().getLast().outroNarration()).contains("Explore the channel");
        assertThat(result.parts().getFirst().nextPartConfirmedLive()).isFalse();
        verify(partRepository, times(3)).save(any());
        verify(seriesRepository).saveAndFlush(any());
    }

    @Test
    void rejectsMissingBeatInsteadOfClaimingFullEpisodeCoverage() {
        var plan = new EpisodeRecapSeriesSubmission(FINGERPRINT, "rev1",
                List.of("B1", "B2", "B3", "B4"), valid().parts());
        assertThatThrownBy(() -> service.register(119L, plan))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("Missing required story beats");
        verifyNoInteractions(partRepository);
    }

    @Test
    void rejectsDuplicatedBeatAcrossParts() {
        var original = valid();
        var copied = new ArrayList<>(original.parts());
        copied.set(1, new EpisodeRecapSeriesSubmission.Part(2, 98.0, 205.0, 110,
                "Second", "This follows the setup and introduces the rival.",
                "Next the final fight.", List.of("B1")));
        assertThatThrownBy(() -> service.register(119L,
                new EpisodeRecapSeriesSubmission(FINGERPRINT, "rev1",
                        List.of("B1", "B2", "B3"), copied)))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("multiply assigned");
    }

    @Test
    void rejectsLargeChapterGapsAndThreeMinuteOverrun() {
        var original = valid();
        var gaps = new ArrayList<>(original.parts());
        gaps.set(1, new EpisodeRecapSeriesSubmission.Part(2, 150.0, 220.0, 105,
                "Second", "Consequence of initial fight.", "Next battle.", List.of("B2")));
        assertThatThrownBy(() -> service.register(119L,
                new EpisodeRecapSeriesSubmission(FINGERPRINT, "rev1",
                        List.of("B1", "B2", "B3"), gaps)))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("chapter transition");
        var longPart = new ArrayList<>(original.parts());
        longPart.set(0, new EpisodeRecapSeriesSubmission.Part(1, 0.0, 100.0, 181,
                "First", "The initial story.", "Next up.", List.of("B1")));
        assertThatThrownBy(() -> service.register(119L,
                new EpisodeRecapSeriesSubmission(FINGERPRINT, "rev1",
                        List.of("B1", "B2", "B3"), longPart)))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("180 seconds");
    }

    @Test
    void rejectsStaleEpisodeFingerprintBeforePersisting() {
        var wrong = new EpisodeRecapSeriesSubmission("stale-source", "rev1",
                valid().requiredBeatIds(), valid().parts());
        assertThatThrownBy(() -> service.register(119L, wrong))
                .isInstanceOf(InvalidOperationException.class)
                .hasMessageContaining("fingerprint");
        verifyNoInteractions(sourceRepository, seriesRepository, partRepository);
    }

    @Test
    void existingIdenticalRevisionReturnsSameRecordsAndConflictingRevisionFails() {
        var once = service.register(119L, valid());
        EpisodeRecapSeriesEntity existing = new EpisodeRecapSeriesEntity();
        existing.setId(51L);
        existing.setSourceContentId(119L);
        existing.setSourceFingerprint(FINGERPRINT);
        existing.setSeriesRevision("rev1");
        existing.setTotalParts(3);
        existing.setStatus("DRAFT");
        existing.setRequiredBeatIdsJson("[\"B1\",\"B2\",\"B3\"]");
        when(seriesRepository.findBySourceContentIdAndSourceFingerprintAndSeriesRevision(
                eq(119L), eq(FINGERPRINT), eq("rev1"))).thenReturn(Optional.of(existing));
        var second = service.register(119L, valid());
        assertThat(second.seriesId()).isEqualTo(once.seriesId());
        verify(seriesRepository, times(1)).saveAndFlush(any());
        var changed = valid();
        var revisedParts = new ArrayList<>(changed.parts());
        revisedParts.set(0, new EpisodeRecapSeriesSubmission.Part(1, 0.0, 100.0, 110,
                "A CHANGED first", "Episode setup", "Onward to the opponent", List.of("B1")));
        assertThatThrownBy(() -> service.register(119L,
                new EpisodeRecapSeriesSubmission(FINGERPRINT, "rev1",
                        changed.requiredBeatIds(), revisedParts)))
                .isInstanceOf(InvalidOperationException.class)
                .hasMessageContaining("already exists");
    }

    @Test
    void outroOnlyClaimsNextPartLiveAfterExplicitConfirmation() {
        assertThat(EpisodeRecapOutroPolicy.outroNarration(2, 6, false))
                .contains("Follow for the next chapter").doesNotContain("is on the channel");
        assertThat(EpisodeRecapOutroPolicy.outroNarration(2, 6, true))
                .contains("Part 3 is on the channel");
        assertThat(EpisodeRecapOutroPolicy.outroNarration(6, 6, false))
                .contains("Explore the channel").doesNotContain("Part 7");
        assertThatThrownBy(() -> EpisodeRecapOutroPolicy.outroNarration(7, 6, false))
                .isInstanceOf(IllegalArgumentException.class);
    }

    private EpisodeRecapSeriesSubmission valid() {
        return new EpisodeRecapSeriesSubmission(FINGERPRINT, "rev1",
                List.of("B1", "B2", "B3"), List.of(
                new EpisodeRecapSeriesSubmission.Part(1, 0.0, 100.0, 110,
                        "First", "Episode setup", "Onward to the opponent", List.of("B1")),
                new EpisodeRecapSeriesSubmission.Part(2, 98.0, 205.0, 105,
                        "Second", "Meet the next opponent", "Final battle next", List.of("B2")),
                new EpisodeRecapSeriesSubmission.Part(3, 202.0, 290.0, 115,
                        "Finale", "Resolution and aftermath", "Episode resolves", List.of("B3"))));
    }
}
