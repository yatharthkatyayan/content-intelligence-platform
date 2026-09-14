package com.yatharth.contentplatform.discovery.source;

import com.yatharth.contentplatform.discovery.ContentSource;
import com.yatharth.contentplatform.discovery.DiscoveredContent;
import com.yatharth.contentplatform.discovery.DiscoveryContext;
import com.yatharth.contentplatform.source.entity.SourceType;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

import java.time.Instant;
import java.util.List;

@Component
@Profile("mock")
public class MockContentSource implements ContentSource {

    @Override
    public SourceType getSourceType() {
        return SourceType.YOUTUBE;
    }

    @Override
    public List<DiscoveredContent> discover(DiscoveryContext context) {

        return List.of(
                new DiscoveredContent(
                        "mock-001",
                        "AI Agents Are Changing Software Development",
                        "A mock piece of content used to test the discovery pipeline.",
                        "https://example.com/mock-content",
                        null,
                        "Mock Creator",
                        Instant.now(),
                        180,
                        100_000L,
                        5_000L,
                        500L
                )
        );
    }
}