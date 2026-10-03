param(
    [string]$TaskName = "ContentPlatformControlAgentUpdater"
)

$ErrorActionPreference = "Stop"

$repoRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
$envFile = Join-Path $repoRoot ".env"
$installRoot = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater"

function Get-DotEnvValue {
    param([string]$Path, [string]$Key)

    if (-not (Test-Path -LiteralPath $Path)) { return $null }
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

$branch = Get-DotEnvValue $envFile "CONTENT_CONTROL_GITHUB_REF"
if (-not $branch) {
    $branch = (& git -C $repoRoot branch --show-current).Trim()
}
if (-not $branch) {
    throw "Could not determine the update branch."
}

New-Item -ItemType Directory -Force -Path $installRoot | Out-Null

$files = @{
    "control-agent-updater-bootstrap.ps1" = "control-agent-updater-bootstrap.ps1"
    "start-control-agent-update-listener.ps1" = "start-control-agent-update-listener.ps1"
    "run-control-agent-update-once.ps1" = "run-control-agent-update-once.ps1"
}

foreach ($entry in $files.GetEnumerator()) {
    $source = Join-Path $PSScriptRoot $entry.Value
    $target = Join-Path $installRoot $entry.Key
    if (-not (Test-Path -LiteralPath $source)) {
        throw "Required updater file is missing: $source"
    }
    Copy-Item -LiteralPath $source -Destination $target -Force
}

$config = @{
    mainRepoPath = $repoRoot
    branch = $branch
}
$config |
    ConvertTo-Json |
    Set-Content -LiteralPath (Join-Path $installRoot "config.json") -Encoding UTF8

$task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($task) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "Removed legacy scheduled updater task: $TaskName"
}

Write-Host ""
Write-Host "Manual Content Platform updater tools installed."
Write-Host "Branch: $branch"
Write-Host "State/tools: $installRoot"
Write-Host ""
Write-Host "Start a work-session listener with:"
Write-Host 'powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"'
Write-Host ""
Write-Host "There is no scheduled updater and nothing runs automatically while idle."
