package com.yatharth.contentplatform.ai;

public class AiRateLimitException extends AiGenerationException {

    private final long retryAfterSeconds;

    public AiRateLimitException(
            String message,
            long retryAfterSeconds
    ) {
        super(message);
        this.retryAfterSeconds = retryAfterSeconds;
    }

    public AiRateLimitException(
            String message,
            long retryAfterSeconds,
            Throwable cause
    ) {
        super(message, cause);
        this.retryAfterSeconds = retryAfterSeconds;
    }

    public long getRetryAfterSeconds() {
        return retryAfterSeconds;
    }
}