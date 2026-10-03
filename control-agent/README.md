# Content Control Agent

The Content Control Agent bridges private GitHub issues to the local Content
Platform HTTP APIs.

It is not a remote shell. Only actions explicitly mapped in app.py can run.

## Command source

The agent polls open issues in the configured private repository. A command
issue title must begin with:

    [CONTROL]

The issue body must contain one JSON object, either raw JSON or inside a JSON
Markdown code fence.

Example:

    {
      "version": 1,
      "action": "episode.preprocess",
      "idempotencyKey": "jjk-s02e05-preprocess-v1",
      "args": {
        "sourceContentId": 90
      }
    }

Mutating actions require idempotencyKey. Completed results are cached in SQLite.
If a previous mutating attempt is still marked PROCESSING after an interruption,
the agent will not replay it automatically.

## Supported actions

- local-media.search
- local-media.inspect
- episode.ingest
- episode.preprocess
- episode.status
- episode.editorial-context
- episode.analysis-proxy
- episode.intelligence.submit
- episode.creative
- moment.plan
- moment.materialized-candidates
- moment.jobs
- moment.queue
- moment.queue-all
- moment.final-plan.get
- moment.final-plan.submit
- media.render
- media.render-repo-file

Large JSON payloads should use repoFile. The agent fetches that JSON from the
private repository using the configured GitHub token and ref.

## GitHub token

Create a fine-grained GitHub personal access token scoped only to this private
repository.

Minimum repository permissions:

- Contents: Read
- Issues: Read and write
- Metadata: Read

Put the token only in the local .env file:

    CONTENT_CONTROL_GITHUB_TOKEN=github_pat_xxx

Do not commit the token.

## Local endpoints

The Docker defaults are:

- Spring Boot: http://host.docker.internal:8080
- media-worker: http://media-worker:8090

Spring Boot can keep running directly on Windows. No public tunnel or inbound
port forwarding is required.

## Start

    docker compose up -d --build content-control-agent

Logs:

    docker compose logs -f content-control-agent

Tests:

    docker compose run --rm content-control-agent python -m unittest test_app

## Safety boundary

The agent does not accept arbitrary URLs, HTTP methods, shell commands, or
filesystem commands. Adding another remote action requires changing the
whitelist in app.py.


## Local media discovery

The local anime library is mounted read-only into the control-agent container.
`local-media.search` only returns supported video files under that mount, and
`local-media.inspect` delegates to the media worker's existing inspection
endpoint. Neither action provides arbitrary filesystem access.
