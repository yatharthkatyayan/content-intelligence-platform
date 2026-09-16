package com.yatharth.contentplatform.source.transcript;

import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceType;
import io.github.thoroldvix.api.Transcript;
import io.github.thoroldvix.api.TranscriptContent;
import io.github.thoroldvix.api.TranscriptApiFactory;
import io.github.thoroldvix.api.TranscriptList;
import io.github.thoroldvix.api.YoutubeTranscriptApi;
import org.springframework.stereotype.Component;

import java.util.List;

@Component
public class YouTubeTranscriptProvider implements TranscriptProvider {

    private final YoutubeTranscriptApi youtubeTranscriptApi;

    public YouTubeTranscriptProvider() {
        this.youtubeTranscriptApi =
                TranscriptApiFactory.createDefault();
    }

    @Override
    public boolean supports(SourceContent sourceContent) {
        return sourceContent.getSource() != null
                && sourceContent.getSource().getType()
                == SourceType.YOUTUBE;
    }

    @Override
    public List<TranscriptSegment> getTranscript(
            SourceContent sourceContent
    ) {
        String videoId = sourceContent.getExternalId();

        try {
            TranscriptList transcriptList =
                    youtubeTranscriptApi.listTranscripts(videoId);

            Transcript transcript =
                    findPreferredTranscript(transcriptList);

            TranscriptContent transcriptContent =
                    transcript.fetch();

            return transcriptContent.getContent()
                    .stream()
                    .map(item -> new TranscriptSegment(
                            item.getText(),
                            (int) item.getStart(),
                            (int) (
                                    item.getStart()
                                            + item.getDur()
                            )
                    ))
                    .toList();

        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to retrieve YouTube transcript for video: "
                            + videoId,
                    exception
            );
        }
    }

    private Transcript findPreferredTranscript(
            TranscriptList transcriptList
    ) {

        // Prefer English, whether manually created
        // or automatically generated.
        try {
            return transcriptList.findTranscript("en");
        } catch (Exception ignored) {
            // Continue with available transcript fallback.
        }

        // Fall back to the first available transcript.
        for (Transcript transcript : transcriptList) {
            return transcript;
        }

        throw new IllegalStateException(
                "No transcripts are available for the YouTube video"
        );
    }
}