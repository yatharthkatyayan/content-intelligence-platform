CREATE TABLE r2_operation_usage (
    id BIGSERIAL PRIMARY KEY,
    billing_month VARCHAR(7) NOT NULL,
    operation_class VARCHAR(16) NOT NULL,
    reserved_operations BIGINT NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_r2_operation_usage_month_class
        UNIQUE (billing_month, operation_class),
    CONSTRAINT chk_r2_operation_usage_nonnegative
        CHECK (reserved_operations >= 0)
);

CREATE INDEX idx_r2_operation_usage_month
    ON r2_operation_usage (billing_month);
