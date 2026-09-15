package com.yatharth.contentplatform.source.segmentation;

import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.util.List;

public interface SourceSegmenter {

    List<SourceSegment> segment(SourceContent sourceContent);
}