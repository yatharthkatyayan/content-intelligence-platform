package com.yatharth.contentplatform.source.anime;

import com.yatharth.contentplatform.source.anime.dto.IngestLocalAnimeEpisodeRequest;
import com.yatharth.contentplatform.source.entity.Source;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.entity.SourceType;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.repository.SourceRepository;
import com.yatharth.contentplatform.source.repository.SourceSegmentRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class LocalAnimeEpisodePersistenceService {

    private final SourceRepository sourceRepository;
    private final SourceContentRepository sourceContentRepository;
    private final SourceSegmentRepository sourceSegmentRepository;

    @Transactional
    public PersistedEpisode persist(
            IngestLocalAnimeEpisodeRequest request,
            String sourceUrl,
            LocalAnimeMediaClient.Inspection inspection,
            LocalAnimeMediaClient.Transcript transcript
    ) {
        Source source = sourceRepository.findByTypeAndEnabledTrue(SourceType.LOCAL_ANIME)
                .orElseGet(this::createLocalAnimeSource);
        String externalId = externalId(request.relativePath());
        SourceContent content = sourceContentRepository
                .findBySourceIdAndExternalId(source.getId(), externalId)
                .orElse(null);

        boolean reusedExisting = content != null;
        if (content == null) {
            content = new SourceContent();
            content.setSource(source);
            content.setExternalId(externalId);
            content.setTitle(displayTitle(request));
            content.setDescription(
                    transcript == null
                            ? "English-dubbed local anime episode; transcript generated during WhisperX preprocessing"
                            : "English-dubbed local anime episode with extracted subtitle transcript"
            );
            content.setUrl(sourceUrl);
            content.setAuthorName(request.animeName());
            content.setDurationSeconds((int) Math.ceil(inspection.durationSeconds()));
            content = sourceContentRepository.save(content);
            log.info("[ANIME-INGEST] Created local anime source content. sourceContentId={}", content.getId());
        } else {
            log.info("[ANIME-INGEST] Reusing local anime source content. sourceContentId={}", content.getId());
        }

        if (transcript != null
                && !sourceSegmentRepository.existsBySourceContentId(content.getId())) {
            log.info("[ANIME-INGEST] Saving {} transcript segments for sourceContentId={}",
                    transcript.cues().size(), content.getId());
            saveTranscriptSegments(content, transcript.cues());
        }

        int segmentCount = sourceSegmentRepository
                .findBySourceContentIdOrderBySegmentIndexAsc(content.getId())
                .size();
        return new PersistedEpisode(content.getId(), content.getTitle(), reusedExisting, segmentCount);
    }

    private Source createLocalAnimeSource() {
        Source source = new Source();
        source.setType(SourceType.LOCAL_ANIME);
        source.setName("Local Anime Library");
        source.setBaseUrl("local-media:///");
        source.setEnabled(true);
        return sourceRepository.save(source);
    }

    private void saveTranscriptSegments(
            SourceContent content,
            List<LocalAnimeMediaClient.Cue> cues
    ) {
        for (int index = 0; index < cues.size(); index++) {
            LocalAnimeMediaClient.Cue cue = cues.get(index);
            SourceSegment segment = new SourceSegment();
            segment.setSourceContent(content);
            segment.setSegmentIndex(index);
            segment.setStartTimeSeconds((int) Math.floor(cue.startTimeSeconds()));
            segment.setEndTimeSeconds(Math.max(
                    segment.getStartTimeSeconds() + 1,
                    (int) Math.ceil(cue.endTimeSeconds())
            ));
            segment.setText(cue.text());
            sourceSegmentRepository.save(segment);
        }
    }

    private String displayTitle(IngestLocalAnimeEpisodeRequest request) {
        String episode = request.episodeNumber() == null
                ? request.episodeName()
                : "Episode " + request.episodeNumber() + " - " + request.episodeName();
        return request.animeName() + " - " + episode;
    }

    private String externalId(String relativePath) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] hash = digest.digest(
                    relativePath.replace('\\', '/').toLowerCase().getBytes(StandardCharsets.UTF_8)
            );
            return "local-anime:" + HexFormat.of().formatHex(hash);
        } catch (NoSuchAlgorithmException exception) {
            throw new IllegalStateException("SHA-256 is unavailable", exception);
        }
    }

    public record PersistedEpisode(
            Long sourceContentId,
            String title,
            boolean reusedExisting,
            int segmentCount
    ) {
    }
}
