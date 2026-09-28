package com.yatharth.contentplatform.content.video.media;

/**
 * HTTP error returned by the external media worker.
 *
 * 4xx responses represent a deterministic request/render-plan problem and are
 * not useful to retry unchanged. 429/5xx remain retryable infrastructure
 * failures.
 */
public class MediaWorkerHttpException extends IllegalStateException {

    private final int statusCode;
    private final String responseBody;

    public MediaWorkerHttpException(
            int statusCode,
            String responseBody
    ) {
        super(
                "Media worker returned HTTP "
                        + statusCode
                        + ": "
                        + responseBody
        );
        this.statusCode = statusCode;
        this.responseBody = responseBody;
    }

    public int getStatusCode() {
        return statusCode;
    }

    public String getResponseBody() {
        return responseBody;
    }

    public boolean isRetryable() {
        return statusCode == 429 || statusCode >= 500;
    }
}
