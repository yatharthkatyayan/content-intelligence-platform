package com.yatharth.contentplatform.youtube.analytics;

/**
 * Operationally actionable safe failure. The message contains only direct API
 * method/stage and request timestamps, never Google response bodies or tokens.
 */
public final class YouTubeLivePreflightBlockedException extends IllegalStateException {
    public YouTubeLivePreflightBlockedException(String message, Throwable cause) {
        super(message, cause);
    }
}
