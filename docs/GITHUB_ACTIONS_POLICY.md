# GitHub Actions Cost and Validation Policy

Updated: 2026-10-06

## Purpose

GitHub Actions is optional remote CI for this repository. It is **not** part of
the runtime Content Platform and is **not** required for anime preprocessing,
caption validation, GPU work, creative rendering, notifications, R2 access,
YouTube analytics/publication, or the local control plane.

The active platform runs through the Spring application, local media worker,
control agent, optional GridShare GPU workers, PostgreSQL state, and the manual
work-session deployment updater.

## Authoritative deployment gate

The manual local updater is the authoritative deploy-time validation path.

For an explicit platform update it:

1. fetches the configured repository branch into the isolated deployment clone;
2. builds the control-agent candidate and runs its unit tests;
3. runs the focused Spring regression suite used by the live platform;
4. builds the Spring API candidate;
5. builds the local media-worker candidate and runs its review/notification/
   WhisperX tests;
6. builds and tests the media bridge;
7. preserves rollback images;
8. waits for an active creative render to become safe to replace;
9. deploys the candidate stack;
10. health-checks the platform and rolls back when replacement fails.

The stable `content-platform-control-agent:local` image is produced by this
local updater from repository source. It does not consume a GitHub Actions
artifact and it does not wait for a GitHub Actions check.

## Hosted Actions policy

All workflows under `.github/workflows/` are manual-only through
`workflow_dispatch`.

Hard rules:

- do not add `push`, `pull_request`, `schedule`, `workflow_run` or other
  automatic hosted-runner triggers without explicit user approval;
- do not run a manual GitHub Actions workflow merely because a commit was made;
- use the local updater/deployment gate for normal development validation;
- use a hosted workflow only when there is a specific reason to validate in a
  GitHub-hosted environment;
- run only the single relevant workflow rather than a broad validation set;
- Windows/macOS hosted runners and long Docker/GPU-image builds require
  especially strong justification because of cost;
- GitHub-hosted validation is never a prerequisite for continuing normal anime
  preprocessing/render/publication work unless the user explicitly makes it one.

Historical documentation that says a prior GitHub Actions run was green records
a past validation result only. It does not mean that workflow remains required
for runtime operation or deployment.

## Current manual workflows

- `validate-control-agent.yml` — optional remote control-agent Python unit tests.
- `validate-control-agent-updater.yml` — optional Windows syntax/Compose check
  for updater scripts.
- `validate-gpu-media-worker.yml` — optional remote GPU-worker Docker build
  sanity check; it does not run an actual GPU workload.
- `validate-notifications-r2.yml` — optional focused Spring notification/R2 tests.
- `validate-platform-capabilities.yml` — optional capability-documentation test.
- `validate-youtube-analytics.yml` — optional focused YouTube analytics tests.
- `validate-youtube-publication-queue.yml` — optional broad publication-stack
  smoke validation.

These workflows may be removed later if they cease to provide diagnostic value,
but keeping them manual-only consumes no hosted-runner minutes until explicitly
dispatched.


## Exception-only usage decision — 2026-10-06

By explicit user decision, GitHub-hosted workflows are not part of the normal
Content Platform development or validation loop.

The reason is cost efficiency:

- the platform already performs authoritative validation during local deployment;
- repeated hosted validation duplicates work already performed by the updater;
- the repository previously generated a large number of hosted workflow runs from
  normal commits, consuming limited monthly runner minutes without materially
  improving the runtime architecture;
- the user prefers to preserve GitHub Actions minutes for rare cases where a
  GitHub-hosted environment provides unique diagnostic value.

Therefore the standing rule is:

**Do not use GitHub Actions unless there is a concrete, exceptional reason that
cannot be answered adequately by the local deployment/test path.**

Examples of potentially justified use:
- reproducing a problem that occurs only on a clean GitHub-hosted runner;
- validating Windows/Linux hosted-runner behavior specifically;
- checking a workflow file itself after a meaningful CI change;
- an explicit one-off diagnostic requested/approved by the user.

Not sufficient justification:
- a normal commit;
- documentation changes;
- ordinary Spring/control-agent/media-worker changes already covered locally;
- "extra confidence" without a specific unresolved risk;
- running every available validation workflow before deployment.

Before manually dispatching any hosted workflow:
1. identify the exact question the hosted run will answer;
2. explain why local validation is insufficient;
3. choose the single smallest relevant workflow;
4. obtain explicit user approval;
5. avoid reruns unless the first result reveals a concrete reason.

Normal development should consume zero GitHub-hosted Actions minutes.

