package com.yatharth.contentplatform.content.pipeline;

import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class ProductionJobLogService {

    private final ProductionJobLogRepository productionJobLogRepository;
    private final ContentProductionJobRepository productionJobRepository;

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void info(Long jobId, String message) {
        save(jobId, "INFO", message);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void warn(Long jobId, String message) {
        save(jobId, "WARN", message);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void error(Long jobId, String message) {
        save(jobId, "ERROR", message);
    }

    private void save(
            Long jobId,
            String level,
            String message
    ) {
        ContentProductionJob job =
                productionJobRepository.getReferenceById(jobId);

        ProductionJobLog log = new ProductionJobLog();
        log.setProductionJob(job);
        log.setLevel(level);
        log.setMessage(message);

        productionJobLogRepository.save(log);
    }
}