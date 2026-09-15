package com.yatharth.contentplatform.source.transcript;

import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceType;
import io.github.thoroldvix.api.YoutubeTranscriptApi;
import io.github.thoroldvix.api.TranscriptContent;
import io.github.thoroldvix.api.TranscriptApiFactory;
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
                && sourceContent.getSource().getType() == SourceType.YOUTUBE;
    }

    @Override
    public List<TranscriptSegment> getTranscript(
            SourceContent sourceContent
    ) {
        String videoId = sourceContent.getExternalId();

        try {
            TranscriptContent transcript =
                    youtubeTranscriptApi.getTranscript(
                            videoId,
                            "en"
                    );

            return transcript.getContent()
                    .stream()
                    .map(item -> new TranscriptSegment(
                            item.getText(),
                            (int) item.getStart(),
                            (int) (item.getStart() + item.getDur())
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
}