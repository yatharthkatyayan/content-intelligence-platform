package com.yatharth.contentplatform.source.transcript;

import com.yatharth.contentplatform.source.entity.SourceContent;

import java.util.List;

public interface TranscriptProvider {

    boolean supports(SourceContent sourceContent);

    List<TranscriptSegment> getTranscript(SourceContent sourceContent);
}