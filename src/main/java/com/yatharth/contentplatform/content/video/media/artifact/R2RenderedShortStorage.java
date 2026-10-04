package com.yatharth.contentplatform.content.video.media.artifact;

import org.springframework.stereotype.Component;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3Configuration;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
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

@Component
public class R2RenderedShortStorage implements RenderedShortStorage {

    private final RenderedShortAccessProperties properties;

    public R2RenderedShortStorage(
            RenderedShortAccessProperties properties
    ) {
        this.properties = properties;
    }

    @Override
    public String provider() {
        return "r2";
    }

    @Override
    public RenderedShortUploadResult upload(
            Long mediaJobId,
            Path localFile
    ) {
        requireConfigured();

        String fileName = localFile.getFileName().toString();
        String objectKey = "rendered-shorts/media-job-"
                + mediaJobId
                + "/"
                + fileName;

        try (S3Client client = s3Client()) {
            client.putObject(
                    PutObjectRequest.builder()
                            .bucket(properties.r2Bucket())
                            .key(objectKey)
                            .contentType("video/mp4")
                            .contentDisposition(
                                    "inline; filename=\"" + fileName + "\""
                            )
                            .build(),
                    RequestBody.fromFile(localFile)
            );
        }

        try {
            return new RenderedShortUploadResult(
                    objectKey,
                    properties.r2Bucket(),
                    Files.size(localFile),
                    sha256(localFile)
            );
        } catch (IOException exception) {
            throw new IllegalStateException(
                    "Rendered Short uploaded but local metadata read failed",
                    exception
            );
        }
    }

    @Override
    public URI presignGet(
            String bucket,
            String objectKey,
            Duration lifetime
    ) {
        requireConfigured();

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

    private S3Client s3Client() {
        return S3Client.builder()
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
