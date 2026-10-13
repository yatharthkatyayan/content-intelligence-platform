package com.yatharth.contentplatform.content.video.media.artifact;

import org.springframework.stereotype.Component;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3Configuration;
import software.amazon.awssdk.services.s3.model.AbortMultipartUploadRequest;
import software.amazon.awssdk.services.s3.model.CompleteMultipartUploadRequest;
import software.amazon.awssdk.services.s3.model.CompletedMultipartUpload;
import software.amazon.awssdk.services.s3.model.CompletedPart;
import software.amazon.awssdk.services.s3.model.CreateMultipartUploadRequest;
import software.amazon.awssdk.services.s3.model.CreateMultipartUploadResponse;
import software.amazon.awssdk.services.s3.model.DeleteObjectRequest;
import software.amazon.awssdk.services.s3.model.ListObjectsV2Request;
import software.amazon.awssdk.services.s3.model.ListObjectsV2Response;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
import software.amazon.awssdk.services.s3.model.S3Object;
import software.amazon.awssdk.services.s3.model.StorageClass;
import software.amazon.awssdk.services.s3.model.UploadPartRequest;
import software.amazon.awssdk.services.s3.model.UploadPartResponse;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;
import software.amazon.awssdk.services.s3.presigner.model.GetObjectPresignRequest;

import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Duration;
import java.util.HexFormat;
import java.util.ArrayList;
import java.util.List;

@Component
public class R2RenderedShortStorage implements RenderedShortStorage {

    static final long ABSOLUTE_HARD_LIMIT_BYTES = 9_000_000_000L;
    static final long DEFAULT_WARNING_BYTES = 8_000_000_000L;

    private final RenderedShortAccessProperties properties;
    private final R2OperationBudgetService operationBudgetService;

    public R2RenderedShortStorage(
            RenderedShortAccessProperties properties,
            R2OperationBudgetService operationBudgetService
    ) {
        this.properties = properties;
        this.operationBudgetService = operationBudgetService;
    }

    @Override
    public String provider() {
        return "r2";
    }

    static final long MULTIPART_RENDER_THRESHOLD_BYTES = 32L * 1024L * 1024L;

    static boolean shouldUseMultipartRenderedShortUpload(long sizeBytes) {
        return sizeBytes >= MULTIPART_RENDER_THRESHOLD_BYTES;
    }

    @Override
    public RenderedShortUploadResult upload(
            Long mediaJobId,
            Path localFile
    ) {
        final long sizeBytes;
        try {
            sizeBytes = Files.size(localFile);
        } catch (IOException exception) {
            throw new IllegalStateException(
                    "Unable to read rendered Short size before R2 upload",
                    exception
            );
        }

        String prefix = "rendered-shorts/media-job-" + mediaJobId + "/";
        String label = "rendered Short media job #" + mediaJobId;
        if (shouldUseMultipartRenderedShortUpload(sizeBytes)) {
            // Bound each HTTP request to 8 MiB instead of one fragile
            // 100+ MiB PutObject; account for every R2 operation up front.
            // Keep SDK retries disabled so the budget ledger stays sound.
            return uploadMultipartFile(prefix, localFile, "video/mp4", label, 1);
        }
        return uploadFile(prefix, localFile, "video/mp4", label);
    }

    public RenderedShortUploadResult uploadAnalysisProxy(
            Long sourceContentId,
            Path localFile
    ) {
        return uploadMultipartFile(
                "analysis-proxies/source-content-" + sourceContentId + "/",
                localFile,
                "video/mp4",
                "analysis proxy source content #" + sourceContentId,
                3
        );
    }

    private RenderedShortUploadResult uploadMultipartFile(
            String objectPrefix,
            Path localFile,
            String contentType,
            String operationLabel,
            int sdkMaxAttempts
    ) {
        requireConfigured();
        String fileName = localFile.getFileName().toString();
        String objectKey = objectPrefix + fileName;
        final long incomingBytes;
        try {
            incomingBytes = Files.size(localFile);
        } catch (IOException exception) {
            throw new IllegalStateException("Unable to read multipart media size before R2 upload", exception);
        }

        long warningBytes = boundedWarningBytes(properties.r2WarningBytes());
        long hardLimitBytes = boundedHardLimitBytes(properties.r2HardLimitBytes());
        long projectedUsageBytes;
        final long partSize = 8L * 1024L * 1024L;

        try (S3Client client = s3Client(sdkMaxAttempts)) {
            BucketUsage usage = bucketUsage(client, properties.r2Bucket(), objectKey);
            projectedUsageBytes = projectedUsageBytes(
                    usage.totalBytes(), usage.existingObjectBytes(), incomingBytes);
            if (projectedUsageBytes > hardLimitBytes) {
                throw new R2StorageLimitExceededException(
                        usage.totalBytes(), incomingBytes, projectedUsageBytes, hardLimitBytes);
            }

            operationBudgetService.reserve(
                    R2OperationClass.CLASS_A,
                    // Conservatively include a possible failure cleanup Abort.
                    3L + Math.max(1L, (incomingBytes + partSize - 1L) / partSize),
                    "Multipart " + operationLabel
            );

            CreateMultipartUploadResponse created = client.createMultipartUpload(
                    CreateMultipartUploadRequest.builder()
                            .bucket(properties.r2Bucket())
                            .key(objectKey)
                            .contentType(contentType)
                            .contentDisposition("inline; filename=\"" + fileName + "\"")
                            .build()
            );
            String uploadId = created.uploadId();
            List<CompletedPart> completed = new ArrayList<>();
            try {
                long offset = 0L;
                int partNumber = 1;
                while (offset < incomingBytes) {
                    long length = Math.min(partSize, incomingBytes - offset);
                    UploadPartResponse uploaded;
                    try (InputStream partInput = Files.newInputStream(localFile)) {
                        partInput.skipNBytes(offset);
                        uploaded = client.uploadPart(
                                UploadPartRequest.builder()
                                        .bucket(properties.r2Bucket())
                                        .key(objectKey)
                                        .uploadId(uploadId)
                                        .partNumber(partNumber)
                                        .contentLength(length)
                                        .build(),
                                RequestBody.fromInputStream(partInput, length)
                        );
                    } catch (IOException exception) {
                        throw new IllegalStateException(
                                "Unable to read multipart media segment",
                                exception
                        );
                    }
                    completed.add(CompletedPart.builder()
                            .partNumber(partNumber)
                            .eTag(uploaded.eTag())
                            .build());
                    offset += length;
                    partNumber++;
                }
                client.completeMultipartUpload(
                        CompleteMultipartUploadRequest.builder()
                                .bucket(properties.r2Bucket())
                                .key(objectKey)
                                .uploadId(uploadId)
                                .multipartUpload(CompletedMultipartUpload.builder()
                                        .parts(completed)
                                        .build())
                                .build()
                );
            } catch (RuntimeException exception) {
                try {
                    client.abortMultipartUpload(
                            AbortMultipartUploadRequest.builder()
                                    .bucket(properties.r2Bucket())
                                    .key(objectKey)
                                    .uploadId(uploadId)
                                    .build());
                } catch (RuntimeException ignored) {
                    // Preserve the original transfer failure.
                }
                throw exception;
            }
        }

        return new RenderedShortUploadResult(
                objectKey,
                properties.r2Bucket(),
                incomingBytes,
                sha256(localFile),
                projectedUsageBytes,
                projectedUsageBytes >= warningBytes
        );
    }

    private RenderedShortUploadResult uploadFile(
            String objectPrefix,
            Path localFile,
            String contentType,
            String operationLabel
    ) {
        requireConfigured();

        String fileName = localFile.getFileName().toString();
        String objectKey = objectPrefix + fileName;

        final long incomingBytes;
        try {
            incomingBytes = Files.size(localFile);
        } catch (IOException exception) {
            throw new IllegalStateException(
                    "Unable to read rendered Short size before R2 upload",
                    exception
            );
        }

        long warningBytes = boundedWarningBytes(properties.r2WarningBytes());
        long hardLimitBytes = boundedHardLimitBytes(properties.r2HardLimitBytes());

        long currentUsageBytes;
        long existingObjectBytes;
        long projectedUsageBytes;

        try (S3Client client = s3Client()) {
            BucketUsage usage = bucketUsage(client, properties.r2Bucket(), objectKey);
            currentUsageBytes = usage.totalBytes();
            existingObjectBytes = usage.existingObjectBytes();
            projectedUsageBytes = projectedUsageBytes(
                    currentUsageBytes,
                    existingObjectBytes,
                    incomingBytes
            );

            if (projectedUsageBytes > hardLimitBytes) {
                throw new R2StorageLimitExceededException(
                        currentUsageBytes,
                        incomingBytes,
                        projectedUsageBytes,
                        hardLimitBytes
                );
            }

            operationBudgetService.reserve(
                    R2OperationClass.CLASS_A,
                    1L,
                    "PutObject " + operationLabel
            );

            client.putObject(
                    PutObjectRequest.builder()
                            .bucket(properties.r2Bucket())
                            .key(objectKey)
                            .contentType(contentType)
                            .contentDisposition(
                                    "inline; filename=\"" + fileName + "\""
                            )
                            .storageClass(StorageClass.STANDARD)
                            .build(),
                    RequestBody.fromFile(localFile)
            );
        }

        return new RenderedShortUploadResult(
                objectKey,
                properties.r2Bucket(),
                incomingBytes,
                sha256(localFile),
                projectedUsageBytes,
                projectedUsageBytes >= warningBytes
        );
    }

    private BucketUsage bucketUsage(
            S3Client client,
            String bucket,
            String targetObjectKey
    ) {
        long totalBytes = 0L;
        long existingObjectBytes = 0L;
        String continuationToken = null;

        do {
            operationBudgetService.reserve(
                    R2OperationClass.CLASS_A,
                    1L,
                    "ListObjectsV2 rendered Short storage usage"
            );

            ListObjectsV2Response response = client.listObjectsV2(
                    ListObjectsV2Request.builder()
                            .bucket(bucket)
                            .continuationToken(continuationToken)
                            .build()
            );

            for (S3Object object : response.contents()) {
                long size = object.size() == null ? 0L : object.size();
                totalBytes += size;
                if (targetObjectKey.equals(object.key())) {
                    existingObjectBytes = size;
                }
            }

            continuationToken = Boolean.TRUE.equals(response.isTruncated())
                    ? response.nextContinuationToken()
                    : null;
        } while (continuationToken != null && !continuationToken.isBlank());

        return new BucketUsage(totalBytes, existingObjectBytes);
    }

    static long projectedUsageBytes(
            long currentUsageBytes,
            long existingObjectBytes,
            long incomingBytes
    ) {
        return Math.max(0L, currentUsageBytes - existingObjectBytes)
                + Math.max(0L, incomingBytes);
    }

    static long boundedWarningBytes(long configured) {
        if (configured <= 0L) {
            return DEFAULT_WARNING_BYTES;
        }
        return Math.min(configured, ABSOLUTE_HARD_LIMIT_BYTES - 1L);
    }

    static long boundedHardLimitBytes(long configured) {
        if (configured <= 0L) {
            return ABSOLUTE_HARD_LIMIT_BYTES;
        }
        return Math.min(configured, ABSOLUTE_HARD_LIMIT_BYTES);
    }

    private record BucketUsage(
            long totalBytes,
            long existingObjectBytes
    ) {
    }

    @Override
    public URI presignGet(
            String bucket,
            String objectKey,
            Duration lifetime
    ) {
        requireConfigured();

        operationBudgetService.reserve(
                R2OperationClass.CLASS_B,
                operationBudgetService.signedGetReserveOperations(),
                "presigned GetObject review capacity"
        );

        try (S3Presigner presigner = presigner()) {
            return presigner.presignGetObject(
                    GetObjectPresignRequest.builder()
                            .signatureDuration(lifetime)
                            .getObjectRequest(request -> request
                                    .bucket(bucket)
                                    .key(objectKey)
                            )
                            .build()
            ).url().toURI();
        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to create rendered Short review URL",
                    exception
            );
        }
    }

    @Override
    public void delete(
            String bucket,
            String objectKey
    ) {
        requireConfigured();

        operationBudgetService.reserve(
                R2OperationClass.CLASS_A,
                1L,
                "DeleteObject temporary rendered Short"
        );

        try (S3Client client = s3Client()) {
            client.deleteObject(
                    DeleteObjectRequest.builder()
                            .bucket(required(bucket, "R2 bucket"))
                            .key(required(objectKey, "R2 object key"))
                            .build()
            );
        }
    }

    private S3Client s3Client() {
        return s3Client(1);
    }

    private S3Client s3Client(int maxAttempts) {
        return S3Client.builder()
                .endpointOverride(endpoint())
                .region(Region.of("auto"))
                .credentialsProvider(credentials())
                .serviceConfiguration(
                        S3Configuration.builder()
                                .pathStyleAccessEnabled(true)
                                .build()
                )
                .overrideConfiguration(
                        configuration -> configuration.retryStrategy(
                                retry -> retry.maxAttempts(maxAttempts)
                        )
                )
                .build();
    }

    private S3Presigner presigner() {
        return S3Presigner.builder()
                .endpointOverride(endpoint())
                .region(Region.of("auto"))
                .credentialsProvider(credentials())
                .serviceConfiguration(
                        S3Configuration.builder()
                                .pathStyleAccessEnabled(true)
                                .build()
                )
                .build();
    }

    private URI endpoint() {
        return URI.create(
                "https://"
                        + required(properties.r2AccountId(), "R2_ACCOUNT_ID")
                        + ".r2.cloudflarestorage.com"
        );
    }

    private StaticCredentialsProvider credentials() {
        return StaticCredentialsProvider.create(
                AwsBasicCredentials.create(
                        required(
                                properties.r2AccessKeyId(),
                                "R2_ACCESS_KEY_ID"
                        ),
                        required(
                                properties.r2SecretAccessKey(),
                                "R2_SECRET_ACCESS_KEY"
                        )
                )
        );
    }

    private void requireConfigured() {
        required(properties.r2AccountId(), "R2_ACCOUNT_ID");
        required(properties.r2Bucket(), "R2_BUCKET");
        required(properties.r2AccessKeyId(), "R2_ACCESS_KEY_ID");
        required(properties.r2SecretAccessKey(), "R2_SECRET_ACCESS_KEY");
    }

    private String required(String value, String name) {
        if (value == null || value.isBlank()) {
            throw new IllegalStateException(
                    name + " is required when rendered Short access is enabled"
            );
        }
        return value.trim();
    }

    private String sha256(Path path) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            try (InputStream input = Files.newInputStream(path)) {
                byte[] buffer = new byte[1024 * 1024];
                int read;
                while ((read = input.read(buffer)) >= 0) {
                    if (read > 0) {
                        digest.update(buffer, 0, read);
                    }
                }
            }
            return HexFormat.of().formatHex(digest.digest());
        } catch (NoSuchAlgorithmException | IOException exception) {
            throw new IllegalStateException(
                    "Failed to fingerprint rendered Short",
                    exception
            );
        }
    }
}
