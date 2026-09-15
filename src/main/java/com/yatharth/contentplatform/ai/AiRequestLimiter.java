package com.yatharth.contentplatform.ai;

import org.springframework.stereotype.Component;

import java.util.concurrent.Semaphore;

@Component
public class AiRequestLimiter {

    private final Semaphore semaphore = new Semaphore(1);

    public <T> T execute(AiOperation<T> operation) {

        boolean acquired = false;

        try {

            semaphore.acquire();
            acquired = true;

            return operation.execute();

        } catch (InterruptedException exception) {

            Thread.currentThread().interrupt();

            throw new AiTransientException(
                    "AI request was interrupted",
                    exception
            );

        } finally {

            if (acquired) {
                semaphore.release();
            }
        }
    }

    @FunctionalInterface
    public interface AiOperation<T> {

        T execute();
    }
}