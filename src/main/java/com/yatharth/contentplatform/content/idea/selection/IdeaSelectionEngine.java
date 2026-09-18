package com.yatharth.contentplatform.content.idea.selection;

import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.util.List;

public interface IdeaSelectionEngine {

    IdeaSelectionResult select(
            ContentCandidate candidate,
            List<ContentIdea> ideas,
            List<SourceSegment> sourceSegments,
            String niche
    );
}