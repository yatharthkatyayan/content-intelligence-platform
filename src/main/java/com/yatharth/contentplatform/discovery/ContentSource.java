package com.yatharth.contentplatform.discovery;

import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceType;

import java.util.List;

public interface ContentSource {

    SourceType getSourceType();

    List<DiscoveredContent> discover(DiscoveryContext context);
}