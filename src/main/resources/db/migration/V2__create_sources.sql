CREATE TABLE sources (
                         id BIGSERIAL PRIMARY KEY,

                         type VARCHAR(30) NOT NULL,
                         name VARCHAR(100) NOT NULL,
                         base_url VARCHAR(500),

                         enabled BOOLEAN NOT NULL DEFAULT TRUE,

                         created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                         updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE source_contents (
                                 id BIGSERIAL PRIMARY KEY,

                                 source_id BIGINT NOT NULL,
                                 external_id VARCHAR(500) NOT NULL,

                                 title VARCHAR(1000) NOT NULL,
                                 description VARCHAR(5000),
                                 url VARCHAR(2000) NOT NULL,
                                 thumbnail_url VARCHAR(2000),

                                 author_name VARCHAR(500),

                                 published_at TIMESTAMP WITH TIME ZONE,

                                 duration_seconds INTEGER,

                                 view_count BIGINT,
                                 like_count BIGINT,
                                 comment_count BIGINT,

                                 discovered_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

                                 CONSTRAINT fk_source_contents_source
                                     FOREIGN KEY (source_id)
                                         REFERENCES sources(id),

                                 CONSTRAINT uk_source_external_id
                                     UNIQUE (source_id, external_id)
);

CREATE INDEX idx_source_content_published_at
    ON source_contents(published_at);

CREATE INDEX idx_source_content_source_id
    ON source_contents(source_id);