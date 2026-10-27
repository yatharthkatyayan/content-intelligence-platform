param(
    [Parameter(Mandatory = $true)]
    [string]$MainRepoPath,

    [Parameter(Mandatory = $true)]
    [string]$DeployRepoPath,

    [Parameter(Mandatory = $true)]
    [string]$Branch
)

$ErrorActionPreference = "Stop"

$mainRepo = [System.IO.Path]::GetFullPath($MainRepoPath)
$deployRepo = [System.IO.Path]::GetFullPath($DeployRepoPath)
$stateRoot = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater"
$logRoot = Join-Path $stateRoot "logs"
$logFile = Join-Path $logRoot "updater.log"
$deployedShaFile = Join-Path $stateRoot "deployed-platform-stack.sha"
$envFile = Join-Path $mainRepo ".env"
$installedBootstrap = Join-Path $stateRoot "control-agent-updater-bootstrap.ps1"
$installedListener = Join-Path $stateRoot "start-control-agent-update-listener.ps1"
$installedOneShot = Join-Path $stateRoot "run-control-agent-update-once.ps1"
$latestBootstrap = Join-Path $deployRepo "ops\control-agent-updater-bootstrap.ps1"
$latestListener = Join-Path $deployRepo "ops\start-control-agent-update-listener.ps1"
$latestOneShot = Join-Path $deployRepo "ops\run-control-agent-update-once.ps1"
$updaterConfig = Join-Path $stateRoot "config.json"
$updaterTaskName = "ContentPlatformControlAgentUpdater"

New-Item -ItemType Directory -Force -Path $stateRoot, $logRoot | Out-Null

function Add-UpdaterLogText {
    param([string]$Text)

    if ($null -eq $Text) {
        return
    }

    $payload = [string]$Text
    if (-not $payload.EndsWith([Environment]::NewLine)) {
        $payload += [Environment]::NewLine
    }

    $utf8 = New-Object System.Text.UTF8Encoding($false)
    $bytes = $utf8.GetBytes($payload)

    for ($attempt = 1; $attempt -le 10; $attempt++) {
        try {
            $stream = [System.IO.File]::Open(
                $logFile,
                [System.IO.FileMode]::Append,
                [System.IO.FileAccess]::Write,
                [System.IO.FileShare]::ReadWrite
            )
            try {
                $stream.Write($bytes, 0, $bytes.Length)
                $stream.Flush()
            }
            finally {
                $stream.Dispose()
            }
            return
        }
        catch [System.IO.IOException] {
            if ($attempt -ge 10) {
                throw
            }
            Start-Sleep -Milliseconds (50 * $attempt)
        }
    }
}

function Write-UpdaterLog {
    param([string]$Message)

    $line = "{0:u} {1}" -f (Get-Date), $Message
    Add-UpdaterLogText $line
}

function Invoke-Checked {
    param(
        [Parameter(Mandatory = $true)]
        [string]$FilePath,

        [Parameter(Mandatory = $true)]
        [string[]]$ArgumentList
    )

    $previousErrorActionPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = "Continue"
        $output = @(& $FilePath @ArgumentList 2>&1)
        $exitCode = $LASTEXITCODE

        foreach ($line in $output) {
            Write-Host ([string]$line)
        }
    }
    finally {
        $ErrorActionPreference = $previousErrorActionPreference
    }

    if ($exitCode -ne 0) {
        foreach ($line in $output) {
            Add-UpdaterLogText ([string]$line)
        }
        throw "$FilePath failed with exit code $exitCode"
    }
}

function Invoke-CheckedLogged {
    param(
        [Parameter(Mandatory = $true)]
        [string]$FilePath,

        [Parameter(Mandatory = $true)]
        [string[]]$ArgumentList,

        [Parameter(Mandatory = $true)]
        [string]$Description
    )

    Write-UpdaterLog $Description

    $previousErrorActionPreference = $ErrorActionPreference
    try {
        # Native tools such as Maven legitimately write JVM warnings to stderr.
        # Do not let PowerShell's ErrorActionPreference=Stop turn stderr text
        # into a false deployment failure. The native exit code is authoritative.
        $ErrorActionPreference = "Continue"

        $output = @(& $FilePath @ArgumentList 2>&1)
        $exitCode = $LASTEXITCODE

        foreach ($line in $output) {
            $text = [string]$line
            Write-Host $text
            Add-UpdaterLogText $text
        }
    }
    finally {
        $ErrorActionPreference = $previousErrorActionPreference
    }

    if ($exitCode -ne 0) {
        # The control-agent exposes only the last 40 updater log lines.
        # Maven's decisive failing test is usually printed earlier than the
        # Maven help/footer, so re-append a bounded actionable failure digest.
        $failureLines = @(
            $output | ForEach-Object { [string]$_ } |
                Where-Object {
                    $_ -match '(?i)(<<< FAILURE!|<<< ERROR!|Tests run:.*Failures: [1-9]|There are test failures|Failed tests:|Failures:|expected:|but was:|AssertionFailedError|ComparisonFailure|Failed to execute goal)'
                } | Select-Object -Last 25
        )
        Write-UpdaterLog "FAILED COMMAND DIAGNOSTICS (bounded extracted assertions)"
        foreach ($line in $failureLines) {
            Add-UpdaterLogText ("[UPDATER_FAILURE] " + $line)
        }
        throw "$FilePath failed with exit code $exitCode"
    }
}

function Get-DotEnvValue {
    param(
        [string]$Path,
        [string]$Key
    )

    if (-not (Test-Path -LiteralPath $Path)) {
        return $null
    }

    foreach ($line in Get-Content -LiteralPath $Path) {
        $trimmed = $line.Trim()
        if (-not $trimmed -or $trimmed.StartsWith("#")) {
            continue
        }

        $prefix = "$Key="
        if ($trimmed.StartsWith($prefix, [System.StringComparison]::Ordinal)) {
            return $trimmed.Substring($prefix.Length).Trim().Trim([char]34).Trim([char]39)
        }
    }

    return $null
}

function Resolve-HostPath {
    param(
        [string]$Value,
        [string]$DefaultRelative
    )

    $candidate = $Value
    if (-not $candidate) {
        $candidate = $DefaultRelative
    }

    $expanded = [Environment]::ExpandEnvironmentVariables($candidate)

    if ([System.IO.Path]::IsPathRooted($expanded)) {
        return [System.IO.Path]::GetFullPath($expanded)
    }

    return [System.IO.Path]::GetFullPath((Join-Path $mainRepo $expanded))
}

function Test-ContainerRunning {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ContainerName
    )

    $names = @(
        & docker ps --filter "status=running" --format "{{.Names}}"
    )

    if ($LASTEXITCODE -ne 0) {
        return $false
    }

    return $names -contains $ContainerName
}

function Test-ImageExists {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Image
    )

    $ids = @(& docker image ls --quiet $Image)
    if ($LASTEXITCODE -ne 0) {
        throw "docker image ls failed for $Image"
    }

    return $ids.Count -gt 0
}

function Test-CanReuseDeployedComponentImage {
    param(
        [Parameter(Mandatory = $true)]
        [string]$SourcePath,

        [Parameter(Mandatory = $true)]
        [string]$StableImage
    )

    # Reuse an already running, tested image ONLY if the source tree is
    # identical to the last healthy deployed revision. A missing baseline or
    # any source change always falls back to a full candidate image build.
    if (-not $currentSha -or -not (Test-ImageExists $StableImage)) {
        return $false
    }

    & git -C $deployRepo cat-file -e "$currentSha^{commit}" 2>$null
    if ($LASTEXITCODE -ne 0) {
        return $false
    }

    & git -C $deployRepo diff --quiet $currentSha HEAD -- $SourcePath
    return ($LASTEXITCODE -eq 0)
}

function Save-RollbackImage {
    param(
        [Parameter(Mandatory = $true)]
        [string]$StableImage,

        [Parameter(Mandatory = $true)]
        [string]$RollbackImage,

        [Parameter(Mandatory = $true)]
        [string]$ContainerName
    )

    if (Test-ImageExists $StableImage) {
        Invoke-Checked "docker" @("tag", $StableImage, $RollbackImage)
        return $true
    }

    if (Test-ContainerRunning $ContainerName) {
        $runningImageId = (& docker inspect --format "{{.Image}}" $ContainerName).Trim()

        if ($LASTEXITCODE -ne 0) {
            throw "Unable to inspect $ContainerName"
        }

        if ($runningImageId) {
            Invoke-Checked "docker" @("tag", $runningImageId, $RollbackImage)
            return $true
        }
    }

    return $false
}

function Install-ManualUpdaterTools {
    foreach ($path in @(
        $latestBootstrap,
        $latestListener,
        $latestOneShot
    )) {
        if (-not (Test-Path -LiteralPath $path)) {
            throw "Latest manual updater file is missing: $path"
        }
    }

    Copy-Item -LiteralPath $latestBootstrap -Destination $installedBootstrap -Force
    Copy-Item -LiteralPath $latestListener -Destination $installedListener -Force
    Copy-Item -LiteralPath $latestOneShot -Destination $installedOneShot -Force

    $config = @{
        mainRepoPath = $mainRepo
        branch = $Branch
    }
    $config |
        ConvertTo-Json |
        Set-Content -LiteralPath $updaterConfig -Encoding UTF8

    $task = Get-ScheduledTask -TaskName $updaterTaskName -ErrorAction SilentlyContinue
    if ($task) {
        Unregister-ScheduledTask -TaskName $updaterTaskName -Confirm:$false
        Write-UpdaterLog "removed legacy scheduled updater task; manual work-session listener is now authoritative"
    }
    else {
        Write-UpdaterLog "manual updater tools installed; no scheduled updater task exists"
    }
}


function Test-SpringHealthy {
    try {
        $response = Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8080/actuator/health" -TimeoutSec 5
        return ([string]$response.status).Trim().ToUpperInvariant() -eq "UP"
    }
    catch {
        return $false
    }
}

function Test-MediaBridgeTunnelConfigured {
    $tunnelEnabled = Get-DotEnvValue $envFile "CONTENT_PLATFORM_MCP_TUNNEL_ENABLED"
    $tunnelId = Get-DotEnvValue $envFile "CONTENT_PLATFORM_MCP_TUNNEL_ID"
    $tunnelApiKey = Get-DotEnvValue $envFile "CONTENT_PLATFORM_MCP_TUNNEL_API_KEY"

    return (
        $tunnelEnabled -eq "true" -and
        [bool]$tunnelId -and
        [bool]$tunnelApiKey
    )
}

function Test-PlatformStackHealthy {
    $bridgeReady = $true

    if (Test-MediaBridgeTunnelConfigured) {
        $bridgeReady = (
            (Test-ContainerRunning "content-platform-media-bridge") -and
            (Test-ContainerRunning "content-platform-media-bridge-tunnel")
        )
    }

    return (
        (Test-ContainerRunning "content-platform-postgres") -and
        (Test-ContainerRunning "content-platform-media-worker") -and
        (Test-ContainerRunning "content-platform-stickman-renderer") -and
        $bridgeReady -and
        (Test-ContainerRunning "content-platform-api") -and
        (Test-ContainerRunning "content-platform-control-agent") -and
        (Test-SpringHealthy)
    )
}

function Get-ActiveCreativeRenderCount {
    if (-not (Test-ContainerRunning "content-platform-postgres")) {
        return 0
    }

    # Avoid a nested shell entirely. PowerShell passes the SQL string as one
    # native-process argument, preserving SQL literals and whitespace.
    $postgresUser = Get-DotEnvValue $envFile "POSTGRES_USER"
    if (-not $postgresUser) { $postgresUser = "content_user" }
    $postgresDb = Get-DotEnvValue $envFile "POSTGRES_DB"
    if (-not $postgresDb) { $postgresDb = "content_platform" }

    $query = "SELECT COUNT(*) FROM media_processing_jobs WHERE status = 'PROCESSING' AND job_type = 'CREATIVE_RENDER';"
    $output = @(
        & docker exec content-platform-postgres psql -U $postgresUser -d $postgresDb -tA -c $query 2>$null
    )

    if ($LASTEXITCODE -ne 0) {
        throw "Unable to determine whether a creative render is active; deployment fails closed."
    }

    $value = ($output | Select-Object -Last 1).Trim()
    $count = 0
    if (-not [int]::TryParse($value, [ref]$count)) {
        throw "Unexpected active-render count from PostgreSQL: $value"
    }
    return $count
}

function Wait-ForCreativeRenderIdle {
    param(
        [int]$PollSeconds = 5
    )

    $loggedWaiting = $false
    while ($true) {
        $activeCount = Get-ActiveCreativeRenderCount
        if ($activeCount -le 0) {
            if ($loggedWaiting) {
                Write-UpdaterLog "active creative render finished; deployment may replace the platform stack"
            }
            return
        }

        if (-not $loggedWaiting) {
            Write-UpdaterLog "deployment waiting for $activeCount active creative render job(s); preprocessing may continue until replacement begins"
            $loggedWaiting = $true
        }
        Start-Sleep -Seconds $PollSeconds
    }
}

function Wait-ForPlatformStack {
    param(
        [int]$TimeoutSeconds = 180
    )

    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)

    do {
        if (Test-PlatformStackHealthy) {
            return
        }

        Start-Sleep -Seconds 3
    }
    while ((Get-Date) -lt $deadline)

    throw "Platform stack did not become healthy within $TimeoutSeconds seconds."
}

function Start-MediaBridgeTunnelIfConfigured {
    $tunnelEnabled = (Get-DotEnvValue $envFile "CONTENT_PLATFORM_MCP_TUNNEL_ENABLED")
    $tunnelId = Get-DotEnvValue $envFile "CONTENT_PLATFORM_MCP_TUNNEL_ID"
    $tunnelApiKey = Get-DotEnvValue $envFile "CONTENT_PLATFORM_MCP_TUNNEL_API_KEY"

    $composeArgs = @(
        "-p", "contentplatform",
        "-f", (Join-Path $deployRepo "docker-compose.yml")
    )
    if (Test-Path -LiteralPath $envFile) {
        $composeArgs += @("--env-file", $envFile)
    }

    if (
        $tunnelEnabled -ne "true" -or
        -not $tunnelId -or
        -not $tunnelApiKey
    ) {
        Write-UpdaterLog "media bridge tunnel disabled or incomplete; removing inactive media bridge/tunnel runtime containers"
        Invoke-Checked "docker" (@("compose") + $composeArgs + @(
            "--profile", "media-bridge-tunnel",
            "rm", "-s", "-f",
            "media-bridge-tunnel",
            "media-bridge"
        ))
        return
    }

    Write-UpdaterLog "starting configured OpenAI Secure MCP tunnel sidecar"
    Invoke-Checked "docker" (@("compose") + $composeArgs + @(
        "--profile", "media-bridge-tunnel",
        "up", "-d", "--no-build",
        "media-bridge",
        "media-bridge-tunnel"
    ))
}

function Write-PlatformContainerInventory {
    $containers = & docker ps -a `
        --filter "label=com.docker.compose.project=contentplatform" `
        --format "{{.Names}}|{{.Status}}"

    if ($LASTEXITCODE -ne 0) {
        throw "Unable to inspect Content Platform Docker containers."
    }

    $summary = ($containers | Sort-Object) -join "; "
    if (-not $summary) {
        $summary = "none"
    }

    Write-UpdaterLog "contentplatform container inventory: $summary"
}

function Start-PlatformStackFromStableImages {
    param(
        [switch]$ForceRecreate
    )

    $animeMedia = Resolve-HostPath (Get-DotEnvValue $envFile "ANIME_MEDIA_HOST_PATH") "local-media"
    $analysisProxy = Resolve-HostPath (Get-DotEnvValue $envFile "ANIME_ANALYSIS_PROXY_HOST_PATH") "analysis-proxy"
    $generated = Resolve-HostPath (Get-DotEnvValue $envFile "CONTENT_PLATFORM_GENERATED_HOST_PATH") "generated"
    $artifactPath = Resolve-HostPath (Get-DotEnvValue $envFile "CONTENT_CONTROL_CLOUD_ARTIFACT_HOST_PATH") "cloud-artifacts"
    $youtubeOAuthConfig = Resolve-HostPath (Get-DotEnvValue $envFile "YOUTUBE_OAUTH_CONFIG_HOST_PATH") "youtube-oauth"
    $youtubeOAuthTokens = Resolve-HostPath (Get-DotEnvValue $envFile "YOUTUBE_OAUTH_TOKENS_HOST_PATH") "youtube-tokens"
    $workerPath = Join-Path $deployRepo "media-worker"

    New-Item -ItemType Directory -Force -Path @(
        $animeMedia,
        $analysisProxy,
        $generated,
        $artifactPath,
        $youtubeOAuthConfig,
        $youtubeOAuthTokens
    ) | Out-Null

    $legacyClientSecret = Join-Path $mainRepo "src\main\resources\youtube\client_secret.json"
    $durableClientSecret = Join-Path $youtubeOAuthConfig "client_secret.json"

    if (
        -not (Test-Path -LiteralPath $durableClientSecret) -and
        (Test-Path -LiteralPath $legacyClientSecret)
    ) {
        Copy-Item -LiteralPath $legacyClientSecret -Destination $durableClientSecret
        Write-UpdaterLog "migrated YouTube OAuth client secret into durable local config"
    }

    $oldAnime = $env:ANIME_MEDIA_HOST_PATH
    $oldAnalysis = $env:ANIME_ANALYSIS_PROXY_HOST_PATH
    $oldGenerated = $env:CONTENT_PLATFORM_GENERATED_HOST_PATH
    $oldArtifacts = $env:CONTENT_CONTROL_CLOUD_ARTIFACT_HOST_PATH
    $oldWorker = $env:CONTENT_CONTROL_REPO_MEDIA_WORKER_HOST_PATH
    $oldYoutubeConfig = $env:YOUTUBE_OAUTH_CONFIG_HOST_PATH
    $oldYoutubeTokens = $env:YOUTUBE_OAUTH_TOKENS_HOST_PATH

    try {
        $env:ANIME_MEDIA_HOST_PATH = $animeMedia
        $env:ANIME_ANALYSIS_PROXY_HOST_PATH = $analysisProxy
        $env:CONTENT_PLATFORM_GENERATED_HOST_PATH = $generated
        $env:CONTENT_CONTROL_CLOUD_ARTIFACT_HOST_PATH = $artifactPath
        $env:CONTENT_CONTROL_REPO_MEDIA_WORKER_HOST_PATH = $workerPath
        $env:YOUTUBE_OAUTH_CONFIG_HOST_PATH = $youtubeOAuthConfig
        $env:YOUTUBE_OAUTH_TOKENS_HOST_PATH = $youtubeOAuthTokens

        $composeArgs = @(
            "-p", "contentplatform",
            "-f", (Join-Path $deployRepo "docker-compose.yml")
        )

        if (Test-Path -LiteralPath $envFile) {
            $composeArgs += @("--env-file", $envFile)
        }

        Invoke-Checked "docker" (@("compose") + $composeArgs + @(
            "up", "-d",
            "--no-build",
            "postgres"
        ))

        $applicationArgs = @(
            "up", "-d",
            "--no-build"
        )

        if ($ForceRecreate) {
            $applicationArgs += "--force-recreate"
        }

        $applicationArgs += @(
            "stickman-renderer",
            "media-worker",
            "content-api",
            "content-control-agent"
        )

        Invoke-Checked "docker" (@("compose") + $composeArgs + $applicationArgs)
    }
    finally {
        $env:ANIME_MEDIA_HOST_PATH = $oldAnime
        $env:ANIME_ANALYSIS_PROXY_HOST_PATH = $oldAnalysis
        $env:CONTENT_PLATFORM_GENERATED_HOST_PATH = $oldGenerated
        $env:CONTENT_CONTROL_CLOUD_ARTIFACT_HOST_PATH = $oldArtifacts
        $env:CONTENT_CONTROL_REPO_MEDIA_WORKER_HOST_PATH = $oldWorker
        $env:YOUTUBE_OAUTH_CONFIG_HOST_PATH = $oldYoutubeConfig
        $env:YOUTUBE_OAUTH_TOKENS_HOST_PATH = $oldYoutubeTokens
    }
}

Write-UpdaterLog "checking platform updates on origin/$Branch"
Invoke-Checked "docker" @("info")

$targetSha = (& git -C $deployRepo rev-parse HEAD).Trim()
if (-not $targetSha) {
    throw "Unable to resolve deployment SHA."
}

$currentSha = ""
if (Test-Path -LiteralPath $deployedShaFile) {
    $currentSha = (Get-Content -LiteralPath $deployedShaFile -Raw).Trim()
}

if ($currentSha -eq $targetSha) {
    Install-ManualUpdaterTools

    if (Test-PlatformStackHealthy) {
        Start-MediaBridgeTunnelIfConfigured
        Write-PlatformContainerInventory
        Write-UpdaterLog "already deployed $targetSha"
        exit 0
    }

    Write-UpdaterLog "deployment is current but the local stack is unhealthy; restarting stable services"

    Start-PlatformStackFromStableImages
    Wait-ForPlatformStack
    Start-MediaBridgeTunnelIfConfigured
    Write-PlatformContainerInventory

    Write-UpdaterLog "recovered deployed stack $targetSha"
    exit 0
}

$shortSha = $targetSha.Substring(0, 12)

$controlCandidate = "content-platform-control-agent:candidate-$shortSha"
$controlStable = "content-platform-control-agent:local"
$controlRollback = "content-platform-control-agent:rollback"

$apiCandidate = "content-platform-api:candidate-$shortSha"
$apiStable = "content-platform-api:local"
$apiRollback = "content-platform-api:rollback"

$mediaCandidate = "content-platform-media-worker:candidate-$shortSha"
$mediaStable = "content-platform-media-worker:local"
$mediaRollback = "content-platform-media-worker:rollback"

$stickmanCandidate = "content-platform-stickman-renderer:candidate-$shortSha"
$stickmanStable = "content-platform-stickman-renderer:local"
$stickmanRollback = "content-platform-stickman-renderer:rollback"

$bridgeCandidate = "content-platform-media-bridge:candidate-$shortSha"
$bridgeStable = "content-platform-media-bridge:local"
$bridgeRollback = "content-platform-media-bridge:rollback"

if (Test-CanReuseDeployedComponentImage "control-agent" $controlStable) {
    Write-UpdaterLog "control-agent source unchanged; reusing last tested deployed image without a Docker Hub lookup"
    Invoke-Checked "docker" @("tag", $controlStable, $controlCandidate)
}
else {
    Write-UpdaterLog "building control-agent candidate $shortSha"
    Invoke-Checked "docker" @(
        "build",
        "-t", $controlCandidate,
        (Join-Path $deployRepo "control-agent")
    )
}

Write-UpdaterLog "running control-agent candidate unit tests"
Invoke-Checked "docker" @(
    "run", "--rm",
    "--entrypoint", "python",
    $controlCandidate,
    "-m", "unittest", "test_app"
)

Invoke-CheckedLogged (Join-Path $deployRepo "mvnw.cmd") @(
    "-f", (Join-Path $deployRepo "pom.xml"),
    "-Dtest=MediaJobNotificationOutboxServiceTests,MediaJobNotificationDispatcherTests,MediaJobNotificationPollerTests,TelegramMediaJobNotificationSenderTests,MediaProcessingJobNotificationWiringTests,MediaProcessingJobServiceTests,MediaProcessingJobProcessorTests,AnimeEpisodeWorkflowNotificationServiceTests,AnimeEpisodeWorkflowServiceTests,AnimeEpisodeWorkflowProcessorTests,AnimeDubTranscriptVerificationServiceTests,AnimeDubTranscriptVerificationContextServiceTests,ApprovedSupplementalSourceCaptionRegistryTests,AnimeMomentHookPipelineServiceTests,AnimeMomentHookFinalEditorialCaptionQualityTests,AnimeMomentHookFinalEditorialPlanServiceTests,AnimeMomentHookReactionTransportTests,RenderedShortArtifactServiceTests,R2RenderedShortStorageTests,R2OperationBudgetServiceTests,PlatformCapabilitiesDocumentationTests,YouTubeOAuthServiceScopesTests,YouTubeVideoMetricsTests,YouTubeAnalyticsSyncServiceTests,YouTubeReachReportingServiceTests,YouTubeReadOnlyPublicationGuardTests,YouTubeLivePreflightServiceTests,YouTubeReleasePlanningLivePreflightTests,ReviewOnlyUploadPolicyTests,ReviewMetadataSafetyTests,ReviewSchedulingSafetyTests,YouTubeReleaseSlotPolicyTests,EpisodeRecapSeriesServiceTests",
    "test"
) "running media job notification unit tests"

Write-UpdaterLog "building Spring API candidate $shortSha"
try {
    Invoke-Checked "docker" @(
        "build",
        "-f", (Join-Path $deployRepo "Dockerfile"),
        "-t", $apiCandidate,
        $deployRepo
    )
}
catch {
    $dockerBuildError = $_.Exception.Message
    if (-not (Test-CanReuseDeployedComponentImage "Dockerfile" $apiStable)) {
        throw
    }

    # The Spring Dockerfile has not changed and the stable JRE image is
    # already available. Docker Hub may be unavailable; build the complete
    # Spring Boot fat jar locally and place it into an isolated candidate
    # derived from the last healthy image. Never mutate the stable tag.
    Write-UpdaterLog "Spring Docker build failed ($dockerBuildError); using offline local-JAR candidate with unchanged deployed Dockerfile"
    Invoke-CheckedLogged (Join-Path $deployRepo "mvnw.cmd") @(
        "-f", (Join-Path $deployRepo "pom.xml"),
        "-DskipTests",
        "package"
    ) "packaging offline Spring candidate"

    $jarFiles = @(
        Get-ChildItem -LiteralPath (Join-Path $deployRepo "target") -File -Filter "*.jar"
    )
    if ($jarFiles.Count -ne 1) {
        throw "Offline Spring candidate requires exactly one packaged target/*.jar, got $($jarFiles.Count)"
    }

    $stagingContainer = "content-platform-api-jar-overlay-$shortSha"
    try {
        Invoke-Checked "docker" @(
            "create", "--name", $stagingContainer, $apiStable
        )
        Invoke-Checked "docker" @(
            "cp", $jarFiles[0].FullName, "${stagingContainer}:/app/app.jar"
        )
        Invoke-Checked "docker" @(
            "commit", $stagingContainer, $apiCandidate
        )
        Write-UpdaterLog "offline Spring API candidate $shortSha packaged on last healthy JRE image"
    }
    finally {
        & docker rm -f $stagingContainer 2>$null | Out-Null
    }
}

# Avoid a multi-gigabyte dependency/model image rebuild when only the media
# worker's Python app and its standalone unit tests changed. Compare against
# the last HEALTHY deployed commit and require unchanged dependency manifests,
# Dockerfile, assets and no deleted app modules. A safe overlay is both faster
# and independent of transient Debian/Docker Hub availability.
$workerSourceChanges = @(
    & git -C $deployRepo diff --name-status $currentSha HEAD -- media-worker
)
$workerDiffHealthy = ($LASTEXITCODE -eq 0)
$workerOverlaySafe = (
    $workerDiffHealthy -and
    $workerSourceChanges.Count -gt 0 -and
    (Test-CanReuseDeployedComponentImage "media-worker/Dockerfile" $mediaStable) -and
    (Test-CanReuseDeployedComponentImage "media-worker/requirements.txt" $mediaStable)
)
if ($workerOverlaySafe) {
    foreach ($change in $workerSourceChanges) {
        $columns = $change -split "`t"
        if ($columns.Count -ne 2 -or $columns[0] -notin @("A", "M") -or
            (-not $columns[1].StartsWith("media-worker/app/") -and
             -not $columns[1].StartsWith("media-worker/tests/"))) {
            $workerOverlaySafe = $false
            break
        }
    }
}

if (Test-CanReuseDeployedComponentImage "media-worker" $mediaStable) {
    Write-UpdaterLog "media-worker source unchanged; reusing last tested deployed image without a Docker Hub lookup"
    Invoke-Checked "docker" @("tag", $mediaStable, $mediaCandidate)
}
elseif ($workerOverlaySafe) {
    # Tests under media-worker/tests are not shipped in the full image;
    # app/ remains the only runtime overlay. No unrelated source is copied.
    $mediaStage = "content-platform-worker-python-overlay-$shortSha"
    try {
        Write-UpdaterLog "media-worker dependency-preserving Python overlay: unchanged Dockerfile/requirements/assets, source additions/modifications only"
        Invoke-Checked "docker" @("create", "--name", $mediaStage, $mediaStable)
        Invoke-Checked "docker" @(
            "cp", ((Join-Path $deployRepo "media-worker/app") + "/."),
            "${mediaStage}:/app/app/"
        )
        Invoke-Checked "docker" @("commit", $mediaStage, $mediaCandidate)
    }
    finally {
        & docker rm -f $mediaStage 2>$null | Out-Null
    }
    # A safe fallback candidate must still be syntactically valid before
    # later functional tests and before any stable image tags are replaced.
    Invoke-Checked "docker" @(
        "run", "--rm", "--entrypoint", "python", $mediaCandidate,
        "-m", "compileall", "-q", "/app/app"
    )
}
else {
    Write-UpdaterLog "building media-worker candidate $shortSha (dependency/assets/base image changed or no verified stable image)"
    Invoke-Checked "docker" @(
        "build", "-t", $mediaCandidate, (Join-Path $deployRepo "media-worker")
    )
}

Write-UpdaterLog "running media-worker notification/review unit tests"
Invoke-Checked "docker" @(
    "run", "--rm",
    "--entrypoint", "python",
    $mediaCandidate,
    "-m", "unittest",
    "app.test_review_artifacts",
    "app.test_asr_resource_diagnostics",
    "app.test_final_short_promotion",
    "app.test_episode2_highlights_final",
    "app.test_visual_finishing",
    "app.test_recap_retention_finish",
    "app.test_recap_branding",
    "app.test_recap_series_archive",
    "app.test_episode_recap_archive",
    "app.test_episode_highlight_archive",
    "app.test_meme_collection_archive",
    "app.test_episode_collection_paths",
    "app.test_picture_grading",
    "app.test_visual_camera_motion",
    "app.test_caption_renderer",
    "app.test_creative_renderer",
    "app.test_meme_short_renderer",
    "app.test_aml_watermark_preview",
    "app.test_aml_neon_brush_preview",
    "app.test_task_notifications",
    "app.test_whisperx_transcriber",
    "app.test_cc_alignment_cues",
    "app.test_groq_transcriber",
    "app.test_local_episode"
)

if (Test-CanReuseDeployedComponentImage "media-bridge" $bridgeStable) {
    Write-UpdaterLog "media-bridge source unchanged; reusing last tested deployed image without a Docker Hub lookup"
    Invoke-Checked "docker" @("tag", $bridgeStable, $bridgeCandidate)
}
else {
    Write-UpdaterLog "building media-bridge candidate $shortSha"
    Invoke-Checked "docker" @(
        "build",
        "-t", $bridgeCandidate,
        (Join-Path $deployRepo "media-bridge")
    )
}

Write-UpdaterLog "running media-bridge unit tests"
Invoke-Checked "docker" @(
    "run", "--rm",
    "--entrypoint", "python",
    $bridgeCandidate,
    "-m", "unittest",
    "test_app"
)

# Standalone original-art service: build & test before swapping the stable tag.
if (Test-CanReuseDeployedComponentImage "stickman-renderer" $stickmanStable) {
    Write-UpdaterLog "stickman renderer unchanged; reusing tested image"
    Invoke-Checked "docker" @("tag", $stickmanStable, $stickmanCandidate)
}
else {
    Write-UpdaterLog "building stickman Remotion/SVG still renderer candidate $shortSha"
    Invoke-Checked "docker" @(
        "build", "-t", $stickmanCandidate,
        (Join-Path $deployRepo "stickman-renderer")
    )
}
Write-UpdaterLog "running stickman SVG reference and PNG geometry tests"
Invoke-Checked "docker" @(
    "run", "--rm", "--entrypoint", "npm",
    $stickmanCandidate, "run", "check"
)

$controlRollbackAvailable = Save-RollbackImage $controlStable $controlRollback "content-platform-control-agent"
$apiRollbackAvailable = Save-RollbackImage $apiStable $apiRollback "content-platform-api"
$mediaRollbackAvailable = Save-RollbackImage $mediaStable $mediaRollback "content-platform-media-worker"
$stickmanRollbackAvailable = Save-RollbackImage $stickmanStable $stickmanRollback "content-platform-stickman-renderer"
$bridgeRollbackAvailable = Save-RollbackImage $bridgeStable $bridgeRollback "content-platform-media-bridge"

Invoke-Checked "docker" @("tag", $controlCandidate, $controlStable)
Invoke-Checked "docker" @("tag", $apiCandidate, $apiStable)
Invoke-Checked "docker" @("tag", $mediaCandidate, $mediaStable)
Invoke-Checked "docker" @("tag", $stickmanCandidate, $stickmanStable)
Invoke-Checked "docker" @("tag", $bridgeCandidate, $bridgeStable)

try {
    # Rendering is not safely preemptible. Background anime preprocessing is:
    # application startup requeues interrupted PROCESSING workflows at the same
    # persisted stage without incrementing retries, and stage services reuse
    # completed/cache-backed artifacts.
    Wait-ForCreativeRenderIdle

    Write-UpdaterLog "deploying local platform stack $shortSha; interrupted preprocessing will resume from persisted stage/cache"

    Start-PlatformStackFromStableImages -ForceRecreate
    Wait-ForPlatformStack
    Start-MediaBridgeTunnelIfConfigured
    Write-PlatformContainerInventory

    Set-Content -LiteralPath $deployedShaFile -Value $targetSha -Encoding ASCII

    Install-ManualUpdaterTools

    Write-UpdaterLog "deployed platform stack $targetSha successfully"
}
catch {
    Write-UpdaterLog ("platform replacement failed: " + $_.Exception.Message)

    if ($controlRollbackAvailable) {
        Invoke-Checked "docker" @("tag", $controlRollback, $controlStable)
    }

    if ($apiRollbackAvailable) {
        Invoke-Checked "docker" @("tag", $apiRollback, $apiStable)
    }

    if ($mediaRollbackAvailable) {
        Invoke-Checked "docker" @("tag", $mediaRollback, $mediaStable)
    }
    if ($stickmanRollbackAvailable) {
        Invoke-Checked "docker" @("tag", $stickmanRollback, $stickmanStable)
    }

    if ($bridgeRollbackAvailable) {
        Invoke-Checked "docker" @("tag", $bridgeRollback, $bridgeStable)
    }

    if (
        $controlRollbackAvailable -and
        $apiRollbackAvailable -and
        $mediaRollbackAvailable -and
        $bridgeRollbackAvailable
    ) {
        Write-UpdaterLog "rolling back the previous local platform stack"

        Start-PlatformStackFromStableImages -ForceRecreate
        Wait-ForPlatformStack
        Start-MediaBridgeTunnelIfConfigured
        Write-PlatformContainerInventory
    }
    else {
        Write-UpdaterLog "no complete previous containerized stack exists yet; leaving deployment state unchanged for automatic retry"
    }

    throw
}
finally {
    foreach ($image in @(
        $controlCandidate,
        $apiCandidate,
        $mediaCandidate,
        $stickmanCandidate,
        $bridgeCandidate
    )) {
        & docker image rm $image 2>$null | Out-Null
    }
}
