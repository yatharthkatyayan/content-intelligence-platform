package com.yatharth.contentplatform.content.admin.dto;

public record DashboardOverviewResponse(
        IdeaCounts ideas,
        ProductionCounts production,
        VideoCounts videos,
        PublicationCounts publications
) {

    public record IdeaCounts(
            long total,
            long selected,
            long pending
    ) {}

    public record ProductionCounts(
            long processing,
            long completed,
            long failed,
            long rejected
    ) {}

    public record VideoCounts(
            long total,
            long publishReady
    ) {}

    public record PublicationCounts(
            long pendingApproval,
            long approved,
            long published
    ) {}
}