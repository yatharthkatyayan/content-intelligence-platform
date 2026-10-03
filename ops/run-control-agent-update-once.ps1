param(
    [string]$ConfigPath = ""
)

$ErrorActionPreference = "Stop"

$stateRoot = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater"
if (-not $ConfigPath) {
    $ConfigPath = Join-Path $stateRoot "config.json"
}

$bootstrapPath = Join-Path $stateRoot "control-agent-updater-bootstrap.ps1"

if (-not (Test-Path -LiteralPath $ConfigPath)) {
    throw "Updater config not found: $ConfigPath"
}
if (-not (Test-Path -LiteralPath $bootstrapPath)) {
    throw "Updater bootstrap not found: $bootstrapPath"
}

& $bootstrapPath -ConfigPath $ConfigPath
if ($LASTEXITCODE -ne 0) {
    throw "Updater bootstrap exited with code $LASTEXITCODE"
}
