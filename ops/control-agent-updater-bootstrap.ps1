param(
    [Parameter(Mandatory = $true)]
    [string]$ConfigPath
)

$ErrorActionPreference = "Stop"

$config = Get-Content -LiteralPath $ConfigPath -Raw | ConvertFrom-Json
$mainRepo = [System.IO.Path]::GetFullPath([string]$config.mainRepoPath)
$branch = [string]$config.branch

$stateRoot = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater"
$deployRepo = Join-Path $stateRoot "deploy-repo"
$logRoot = Join-Path $stateRoot "logs"
$logFile = Join-Path $logRoot "updater.log"

New-Item -ItemType Directory -Force -Path $stateRoot, $logRoot | Out-Null

function Write-UpdaterLog {
    param([string]$Message)
    $line = "{0:u} {1}" -f (Get-Date), $Message
    Add-Content -LiteralPath $logFile -Value $line -Encoding UTF8
}

$mutex = New-Object System.Threading.Mutex($false, "ContentPlatformControlAgentUpdater")
if (-not $mutex.WaitOne(0)) {
    Write-UpdaterLog "another updater run is already active; exiting"
    exit 0
}

try {
    if (-not (Test-Path -LiteralPath (Join-Path $mainRepo ".git"))) {
        throw "Main repository is not a Git checkout: $mainRepo"
    }

    $origin = (& git -C $mainRepo remote get-url origin).Trim()
    if (-not $origin) {
        throw "Could not resolve the Git origin URL."
    }

    if (-not (Test-Path -LiteralPath (Join-Path $deployRepo ".git"))) {
        Write-UpdaterLog "creating isolated deployment clone"
        if (Test-Path -LiteralPath $deployRepo) {
            Remove-Item -LiteralPath $deployRepo -Recurse -Force
        }
        & git clone --no-checkout $origin $deployRepo
        if ($LASTEXITCODE -ne 0) { throw "git clone failed with exit code $LASTEXITCODE" }
    }

    Write-UpdaterLog "fetching origin/$branch"
    & git -C $deployRepo fetch origin $branch --prune
    if ($LASTEXITCODE -ne 0) { throw "git fetch failed with exit code $LASTEXITCODE" }

    & git -C $deployRepo checkout --detach --force FETCH_HEAD
    if ($LASTEXITCODE -ne 0) { throw "git checkout failed with exit code $LASTEXITCODE" }

    & git -C $deployRepo reset --hard FETCH_HEAD
    if ($LASTEXITCODE -ne 0) { throw "git reset failed with exit code $LASTEXITCODE" }

    & git -C $deployRepo clean -fdx
    if ($LASTEXITCODE -ne 0) { throw "git clean failed with exit code $LASTEXITCODE" }

    $updater = Join-Path $deployRepo "ops\control-agent-updater.ps1"
    if (-not (Test-Path -LiteralPath $updater)) {
        throw "Latest branch does not contain updater implementation: $updater"
    }

    & $updater -MainRepoPath $mainRepo -DeployRepoPath $deployRepo -Branch $branch
    if ($LASTEXITCODE -ne 0) { throw "Updater implementation exited with code $LASTEXITCODE" }
}
catch {
    Write-UpdaterLog ("FAILED: " + $_.Exception.Message)
    throw
}
finally {
    $mutex.ReleaseMutex()
    $mutex.Dispose()
}
