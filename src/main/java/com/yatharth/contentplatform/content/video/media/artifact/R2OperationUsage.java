package com.yatharth.contentplatform.content.video.media.artifact;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(
        name = "r2_operation_usage",
        uniqueConstraints = @UniqueConstraint(
                name = "uq_r2_operation_usage_month_class",
                columnNames = {"billing_month", "operation_class"}
        )
)
@Getter
@Setter
public class R2OperationUsage {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "billing_month", nullable = false, length = 7)
    private String billingMonth;

    @Enumerated(EnumType.STRING)
    @Column(name = "operation_class", nullable = false, length = 16)
    private R2OperationClass operationClass;

    @Column(name = "reserved_operations", nullable = false)
    private Long reservedOperations;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;
}
