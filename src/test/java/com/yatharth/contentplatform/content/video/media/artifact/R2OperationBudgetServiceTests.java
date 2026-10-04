package com.yatharth.contentplatform.content.video.media.artifact;

import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationOutboxService;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationKind;
import com.yatharth.contentplatform.content.video.media.notification.PlatformNotificationRequest;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

class R2OperationBudgetServiceTests {

    @Test
    void configurationCanLowerButNeverRaiseOperationHardLimits() {
        assertThat(
                R2OperationBudgetService.boundedClassAHardLimit(950_000L)
        ).isEqualTo(900_000L);
        assertThat(
                R2OperationBudgetService.boundedClassAHardLimit(750_000L)
        ).isEqualTo(750_000L);

        assertThat(
                R2OperationBudgetService.boundedClassBHardLimit(9_500_000L)
        ).isEqualTo(9_000_000L);
        assertThat(
                R2OperationBudgetService.boundedClassBHardLimit(7_500_000L)
        ).isEqualTo(7_500_000L);
    }

    @Test
    void reservationIsPersistedBeforeTheRemoteOperationCanRun() {
        R2OperationUsageRepository repository =
                mock(R2OperationUsageRepository.class);
        MediaJobNotificationOutboxService notifications =
                mock(MediaJobNotificationOutboxService.class);

        R2OperationUsage usage = usage(
                R2OperationClass.CLASS_A,
                42L
        );

        when(repository.findForUpdate(
                any(String.class),
                eq(R2OperationClass.CLASS_A)
        )).thenReturn(Optional.of(usage));

        R2OperationBudgetService service =
                new R2OperationBudgetService(
                        repository,
                        properties(),
                        notifications
                );

        long after = service.reserve(
                R2OperationClass.CLASS_A,
                1L,
                "PutObject test"
        );

        assertThat(after).isEqualTo(43L);
        assertThat(usage.getReservedOperations()).isEqualTo(43L);
        verify(repository).ensureRow(
                any(String.class),
                eq("CLASS_A")
        );
        verify(repository).save(usage);
        verifyNoInteractions(notifications);
    }

    @Test
    void hardLimitBlocksWithoutIncrementingAndNotifies() {
        R2OperationUsageRepository repository =
                mock(R2OperationUsageRepository.class);
        MediaJobNotificationOutboxService notifications =
                mock(MediaJobNotificationOutboxService.class);

        R2OperationUsage usage = usage(
                R2OperationClass.CLASS_A,
                900_000L
        );

        when(repository.findForUpdate(
                any(String.class),
                eq(R2OperationClass.CLASS_A)
        )).thenReturn(Optional.of(usage));

        R2OperationBudgetService service =
                new R2OperationBudgetService(
                        repository,
                        properties(),
                        notifications
                );

        assertThatThrownBy(() ->
                service.reserve(
                        R2OperationClass.CLASS_A,
                        1L,
                        "ListObjectsV2 test"
                )
        )
                .isInstanceOf(R2OperationLimitExceededException.class)
                .hasMessageContaining("900001 projected")
                .hasMessageContaining("900000");

        assertThat(usage.getReservedOperations()).isEqualTo(900_000L);
        verify(repository, never()).save(any(R2OperationUsage.class));

        var captor = org.mockito.ArgumentCaptor.forClass(
                PlatformNotificationRequest.class
        );
        verify(notifications).recordPlatformEvent(captor.capture());

        assertThat(captor.getValue().notificationKind())
                .isEqualTo(PlatformNotificationKind.ACTION_REQUIRED);
        assertThat(captor.getValue().taskStatus())
                .isEqualTo("BLOCKED");
        assertThat(captor.getValue().title())
                .contains("Class A")
                .contains("blocked");
    }

    @Test
    void signedReviewUrlReservesOneHundredClassBReadsByDefault() {
        R2OperationUsageRepository repository =
                mock(R2OperationUsageRepository.class);
        MediaJobNotificationOutboxService notifications =
                mock(MediaJobNotificationOutboxService.class);

        R2OperationBudgetService service =
                new R2OperationBudgetService(
                        repository,
                        properties(),
                        notifications
                );

        assertThat(service.signedGetReserveOperations())
                .isEqualTo(100L);
    }

    private R2OperationUsage usage(
            R2OperationClass operationClass,
            long reservedOperations
    ) {
        R2OperationUsage usage = new R2OperationUsage();
        usage.setId(1L);
        usage.setBillingMonth("2026-10");
        usage.setOperationClass(operationClass);
        usage.setReservedOperations(reservedOperations);
        usage.setUpdatedAt(Instant.now());
        return usage;
    }

    private RenderedShortAccessProperties properties() {
        return new RenderedShortAccessProperties(
                true,
                "r2",
                "/app/generated/videos",
                3000,
                5,
                30,
                1440,
                900000,
                72,
                "account",
                "bucket",
                "access",
                "secret",
                8_000_000_000L,
                9_000_000_000L,
                800_000L,
                900_000L,
                8_000_000L,
                9_000_000L,
                100L
        );
    }
}
