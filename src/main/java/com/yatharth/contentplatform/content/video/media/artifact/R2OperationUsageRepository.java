package com.yatharth.contentplatform.content.video.media.artifact;

import jakarta.persistence.LockModeType;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.Optional;

@Repository
public interface R2OperationUsageRepository
        extends JpaRepository<R2OperationUsage, Long> {

    @Modifying
    @Query(
            value = """
                    INSERT INTO r2_operation_usage (
                        billing_month,
                        operation_class,
                        reserved_operations,
                        updated_at
                    )
                    VALUES (:billingMonth, :operationClass, 0, NOW())
                    ON CONFLICT (billing_month, operation_class)
                    DO NOTHING
                    """,
            nativeQuery = true
    )
    int ensureRow(
            @Param("billingMonth") String billingMonth,
            @Param("operationClass") String operationClass
    );

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("""
            SELECT usage
            FROM R2OperationUsage usage
            WHERE usage.billingMonth = :billingMonth
              AND usage.operationClass = :operationClass
            """)
    Optional<R2OperationUsage> findForUpdate(
            @Param("billingMonth") String billingMonth,
            @Param("operationClass") R2OperationClass operationClass
    );
}
