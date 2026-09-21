package com.yatharth.contentplatform.content.pipeline;

import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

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

    @Transactional(readOnly = true)
    public List<ProductionJobLogResponse> getLogs(Long jobId) {

        if (!productionJobRepository.existsById(jobId)) {
            throw new IllegalArgumentException(
                    "Production job not found: " + jobId
            );
        }

        return productionJobLogRepository
                .findByProductionJobIdOrderByCreatedAtAsc(jobId)
                .stream()
                .map(ProductionJobLogResponse::from)
                .toList();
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