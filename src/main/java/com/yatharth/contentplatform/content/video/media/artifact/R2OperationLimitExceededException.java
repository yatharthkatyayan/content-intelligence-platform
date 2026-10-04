package com.yatharth.contentplatform.content.video.media.artifact;

public class R2OperationLimitExceededException extends RuntimeException {

    private final R2OperationClass operationClass;
    private final String billingMonth;
    private final long currentOperations;
    private final long requestedOperations;
    private final long projectedOperations;
    private final long hardLimitOperations;

    public R2OperationLimitExceededException(
            R2OperationClass operationClass,
            String billingMonth,
            long currentOperations,
            long requestedOperations,
            long projectedOperations,
            long hardLimitOperations
    ) {
        super(
                "R2 " + operationClass
                        + " operation safety cap would be exceeded: "
                        + projectedOperations
                        + " projected > "
                        + hardLimitOperations
        );
        this.operationClass = operationClass;
        this.billingMonth = billingMonth;
        this.currentOperations = currentOperations;
        this.requestedOperations = requestedOperations;
        this.projectedOperations = projectedOperations;
        this.hardLimitOperations = hardLimitOperations;
    }

    public R2OperationClass getOperationClass() {
        return operationClass;
    }

    public String getBillingMonth() {
        return billingMonth;
    }

    public long getCurrentOperations() {
        return currentOperations;
    }

    public long getRequestedOperations() {
        return requestedOperations;
    }

    public long getProjectedOperations() {
        return projectedOperations;
    }

    public long getHardLimitOperations() {
        return hardLimitOperations;
    }
}
