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
$deployedShaFile = Join-Path $stateRoot "deployed-control-agent.sha"
$envFile = Join-Path $mainRepo ".env"

New-Item -ItemType Directory -Force -Path $stateRoot, $logRoot | Out-Null

function Write-UpdaterLog {
    param([string]$Message)
    $line = "{0:u} {1}" -f (Get-Date), $Message
    Add-Content -LiteralPath $logFile -Value $line -Encoding UTF8
}

function Invoke-Checked {
    param(
        [Parameter(Mandatory = $true)]
        [string]$FilePath,

        [Parameter(Mandatory = $true)]
        [string[]]$ArgumentList
    )

    & $FilePath @ArgumentList
    if ($LASTEXITCODE -ne 0) {
        throw "$FilePath failed with exit code $LASTEXITCODE"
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
        if (-not $trimmed -or $trimmed.StartsWith("#")) { continue }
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

function Test-ControlAgentRunning {
    try {
        $state = (& docker inspect --format "{{.State.Running}}" content-platform-control-agent 2>$null).Trim()
        return $state -eq "true"
    }
    catch {
        return $false
    }
}

function Start-ControlAgentFromStableImage {
    $animeMedia = Resolve-HostPath (Get-DotEnvValue $envFile "ANIME_MEDIA_HOST_PATH") "local-media"
    $artifactPath = Resolve-HostPath (Get-DotEnvValue $envFile "CONTENT_CONTROL_CLOUD_ARTIFACT_HOST_PATH") "cloud-artifacts"
    $workerPath = Join-Path $deployRepo "media-worker"

    $oldAnime = $env:ANIME_MEDIA_HOST_PATH
    $oldArtifacts = $env:CONTENT_CONTROL_CLOUD_ARTIFACT_HOST_PATH
    $oldWorker = $env:CONTENT_CONTROL_REPO_MEDIA_WORKER_HOST_PATH

    try {
        $env:ANIME_MEDIA_HOST_PATH = $animeMedia
        $env:CONTENT_CONTROL_CLOUD_ARTIFACT_HOST_PATH = $artifactPath
        $env:CONTENT_CONTROL_REPO_MEDIA_WORKER_HOST_PATH = $workerPath

        $composeArgs = @(
            "-p", "contentplatform",
            "-f", (Join-Path $deployRepo "docker-compose.yml")
        )
        if (Test-Path -LiteralPath $envFile) {
            $composeArgs += @("--env-file", $envFile)
        }
        $composeArgs += @(
            "up", "-d",
            "--no-deps",
            "--no-build",
            "--force-recreate",
            "content-control-agent"
        )

        Invoke-Checked "docker" (@("compose") + $composeArgs)
    }
    finally {
        $env:ANIME_MEDIA_HOST_PATH = $oldAnime
        $env:CONTENT_CONTROL_CLOUD_ARTIFACT_HOST_PATH = $oldArtifacts
        $env:CONTENT_CONTROL_REPO_MEDIA_WORKER_HOST_PATH = $oldWorker
    }
}

Write-UpdaterLog "checking control-agent updates on origin/$Branch"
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
    if (-not (Test-ControlAgentRunning)) {
        Write-UpdaterLog "agent image is current but container is down; restarting"
        Start-ControlAgentFromStableImage
    }
    else {
        Write-UpdaterLog "already deployed $targetSha"
    }
    exit 0
}

$shortSha = $targetSha.Substring(0, 12)
$candidateImage = "content-platform-control-agent:candidate-$shortSha"
$stableImage = "content-platform-control-agent:local"
$rollbackImage = "content-platform-control-agent:rollback"

Write-UpdaterLog "building candidate $shortSha"
Invoke-Checked "docker" @(
    "build",
    "-t", $candidateImage,
    (Join-Path $deployRepo "control-agent")
)

Write-UpdaterLog "running candidate unit tests"
Invoke-Checked "docker" @(
    "run", "--rm",
    "--entrypoint", "python",
    $candidateImage,
    "-m", "unittest", "test_app"
)

$stableExists = $false
$stableImageIds = @(& docker image ls --quiet $stableImage)
if ($LASTEXITCODE -ne 0) {
    throw "docker image ls failed with exit code $LASTEXITCODE"
}
if ($stableImageIds.Count -gt 0) {
    $stableExists = $true
    Invoke-Checked "docker" @("tag", $stableImage, $rollbackImage)
}

Invoke-Checked "docker" @("tag", $candidateImage, $stableImage)

try {
    Write-UpdaterLog "replacing content-control-agent with $shortSha"
    Start-ControlAgentFromStableImage
    Start-Sleep -Seconds 8

    if (-not (Test-ControlAgentRunning)) {
        throw "Replacement control agent did not remain running."
    }

    Set-Content -LiteralPath $deployedShaFile -Value $targetSha -Encoding ASCII
    Write-UpdaterLog "deployed $targetSha successfully"
}
catch {
    Write-UpdaterLog ("replacement failed: " + $_.Exception.Message)

    if ($stableExists) {
        Write-UpdaterLog "rolling back to previous stable image"
        Invoke-Checked "docker" @("tag", $rollbackImage, $stableImage)
        Start-ControlAgentFromStableImage
    }
    throw
}
finally {
    & docker image rm $candidateImage *> $null
}
