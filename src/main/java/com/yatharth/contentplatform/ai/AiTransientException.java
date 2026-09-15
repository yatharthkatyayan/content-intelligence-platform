package com.yatharth.contentplatform.ai;

public class AiTransientException extends AiGenerationException {

    public AiTransientException(String message) {
        super(message);
    }

    public AiTransientException(String message, Throwable cause) {
        super(message, cause);
    }
}