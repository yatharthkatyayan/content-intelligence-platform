package com.yatharth.contentplatform.content.video.media.artifact;

import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationOutboxService;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationKind;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationRequest;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.time.YearMonth;
import java.time.ZoneOffset;
import java.util.Locale;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class R2OperationBudgetService {

    static final long CLOUDFLARE_CLASS_A_FREE_OPERATIONS = 1_000_000L;
    static final long CLOUDFLARE_CLASS_B_FREE_OPERATIONS = 10_000_000L;

    static final long ABSOLUTE_CLASS_A_HARD_LIMIT = 900_000L;
    static final long DEFAULT_CLASS_A_WARNING = 800_000L;

    static final long ABSOLUTE_CLASS_B_HARD_LIMIT = 9_000_000L;
    static final long DEFAULT_CLASS_B_WARNING = 8_000_000L;

    static final long DEFAULT_SIGNED_GET_RESERVE_OPERATIONS = 100L;

    private final R2OperationUsageRepository repository;
    private final RenderedShortAccessProperties properties;
    private final MediaJobNotificationOutboxService notificationOutboxService;

    @Transactional(
            propagation = Propagation.REQUIRES_NEW,
            noRollbackFor = R2OperationLimitExceededException.class
    )
    public long reserve(
            R2OperationClass operationClass,
            long operations,
            String purpose
    ) {
        if (operationClass == null) {
            throw new IllegalArgumentException("R2 operation class is required");
        }
        if (operations <= 0L) {
            throw new IllegalArgumentException(
                    "R2 operation reservation must be positive"
            );
        }

        String billingMonth = YearMonth.now(ZoneOffset.UTC).toString();
        long hardLimit = hardLimit(operationClass);
        long warningLimit = warningLimit(operationClass, hardLimit);

        repository.ensureRow(
                billingMonth,
                operationClass.name()
        );

        R2OperationUsage usage = repository.findForUpdate(
                        billingMonth,
                        operationClass
                )
                .orElseThrow(() ->
                        new IllegalStateException(
                                "R2 operation usage row could not be locked"
                        )
                );

        long current = usage.getReservedOperations() == null
                ? 0L
                : usage.getReservedOperations();
        long projected = safeAdd(current, operations);

        if (projected > hardLimit) {
            recordGuardNotification(
                    operationClass,
                    billingMonth,
                    "BLOCKED",
                    current,
                    operations,
                    projected,
                    hardLimit,
                    purpose
            );
            throw new R2OperationLimitExceededException(
                    operationClass,
                    billingMonth,
                    current,
                    operations,
                    projected,
                    hardLimit
            );
        }

        usage.setReservedOperations(projected);
        usage.setUpdatedAt(Instant.now());
        repository.save(usage);

        if (projected >= warningLimit) {
            recordGuardNotification(
                    operationClass,
                    billingMonth,
                    "WARNING",
                    current,
                    operations,
                    projected,
                    hardLimit,
                    purpose
            );
        }

        return projected;
    }

    public long signedGetReserveOperations() {
        long configured = properties.r2SignedGetReserveOperations();
        long candidate = configured <= 0L
                ? DEFAULT_SIGNED_GET_RESERVE_OPERATIONS
                : configured;
        return Math.max(
                1L,
                Math.min(candidate, hardLimit(R2OperationClass.CLASS_B))
        );
    }

    private long hardLimit(R2OperationClass operationClass) {
        return switch (operationClass) {
            case CLASS_A -> boundedClassAHardLimit(
                    properties.r2ClassAHardLimitOperations()
            );
            case CLASS_B -> boundedClassBHardLimit(
                    properties.r2ClassBHardLimitOperations()
            );
        };
    }

    private long warningLimit(
            R2OperationClass operationClass,
            long hardLimit
    ) {
        return switch (operationClass) {
            case CLASS_A -> boundedWarning(
                    properties.r2ClassAWarningOperations(),
                    DEFAULT_CLASS_A_WARNING,
                    hardLimit
            );
            case CLASS_B -> boundedWarning(
                    properties.r2ClassBWarningOperations(),
                    DEFAULT_CLASS_B_WARNING,
                    hardLimit
            );
        };
    }

    static long boundedClassAHardLimit(long configured) {
        if (configured <= 0L) {
            return ABSOLUTE_CLASS_A_HARD_LIMIT;
        }
        return Math.min(configured, ABSOLUTE_CLASS_A_HARD_LIMIT);
    }

    static long boundedClassBHardLimit(long configured) {
        if (configured <= 0L) {
            return ABSOLUTE_CLASS_B_HARD_LIMIT;
        }
        return Math.min(configured, ABSOLUTE_CLASS_B_HARD_LIMIT);
    }

    static long boundedWarning(
            long configured,
            long defaultWarning,
            long hardLimit
    ) {
        long candidate = configured <= 0L
                ? defaultWarning
                : configured;
        return Math.max(1L, Math.min(candidate, hardLimit));
    }

    private long safeAdd(long left, long right) {
        try {
            return Math.addExact(left, right);
        } catch (ArithmeticException exception) {
            return Long.MAX_VALUE;
        }
    }

    private void recordGuardNotification(
            R2OperationClass operationClass,
            String billingMonth,
            String status,
            long current,
            long requested,
            long projected,
            long hardLimit,
            String purpose
    ) {
        String classLabel = operationClass == R2OperationClass.CLASS_A
                ? "Class A"
                : "Class B";
        boolean blocked = "BLOCKED".equals(status);

        notificationOutboxService.recordPlatformEvent(
                new PlatformNotificationRequest(
                        PlatformNotificationKind.ACTION_REQUIRED,
                        "content-api",
                        "r2-operation-"
                                + operationClass.name().toLowerCase(Locale.ROOT)
                                + "-"
                                + billingMonth,
                        "R2_OPERATION_GUARD",
                        status,
                        (blocked ? "🛑 " : "⚠️ ")
                                + "R2 "
                                + classLabel
                                + " operations "
                                + (blocked ? "blocked" : "warning"),
                        formatOperations(projected)
                                + (blocked ? " projected" : " reserved")
                                + " • "
                                + formatOperations(hardLimit)
                                + " safety cap",
                        null,
                        null,
                        null,
                        Map.of(
                                "operationClass", operationClass.name(),
                                "billingMonth", billingMonth,
                                "currentOperations", current,
                                "requestedOperations", requested,
                                "projectedOperations", projected,
                                "hardLimitOperations", hardLimit,
                                "purpose", normalizePurpose(purpose)
                        )
                )
        );
    }

    private String normalizePurpose(String purpose) {
        if (purpose == null || purpose.isBlank()) {
            return "unspecified";
        }
        String trimmed = purpose.trim();
        return trimmed.length() <= 120
                ? trimmed
                : trimmed.substring(0, 120);
    }

    private String formatOperations(long operations) {
        return String.format(Locale.ROOT, "%,d", operations);
    }
}
