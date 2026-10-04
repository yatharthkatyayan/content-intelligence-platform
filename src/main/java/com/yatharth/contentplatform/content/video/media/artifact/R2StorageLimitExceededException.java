package com.yatharth.contentplatform.content.video.media.artifact;

public class R2StorageLimitExceededException extends RuntimeException {

    private final long currentUsageBytes;
    private final long incomingBytes;
    private final long projectedUsageBytes;
    private final long hardLimitBytes;

    public R2StorageLimitExceededException(
            long currentUsageBytes,
            long incomingBytes,
            long projectedUsageBytes,
            long hardLimitBytes
    ) {
        super(
                "R2 storage safety cap would be exceeded: projected="
                        + projectedUsageBytes
                        + " bytes, cap="
                        + hardLimitBytes
                        + " bytes"
        );
        this.currentUsageBytes = currentUsageBytes;
        this.incomingBytes = incomingBytes;
        this.projectedUsageBytes = projectedUsageBytes;
        this.hardLimitBytes = hardLimitBytes;
    }

    public long getCurrentUsageBytes() {
        return currentUsageBytes;
    }

    public long getIncomingBytes() {
        return incomingBytes;
    }

    public long getProjectedUsageBytes() {
        return projectedUsageBytes;
    }

    public long getHardLimitBytes() {
        return hardLimitBytes;
    }
}
