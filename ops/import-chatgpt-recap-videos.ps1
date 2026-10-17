# Import three known Sendai recap MP4 downloads to the local Content Platform.
# There is no direct ChatGPT /mnt/data -> Windows filesystem connection.
[CmdletBinding()]
param(
    [string]$SourceDirectory = (Join-Path $env:USERPROFILE "Downloads"),
    [string]$ProjectRoot = "",
    [string]$GeneratedRoot = ""
)
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$files = @(
    @{ Name="source119-sendai-recap-part1-native-square-retentionfix-v4.mp4"; Size=74853223; Hash="46b00b98053b35d7fc6e07fb51ff977c0e1762317bc227b6929c2e8ea9bc88ef" },
    @{ Name="source119-sendai-recap-part2-uro-and-fujiwara-retentionfix-v2.mp4"; Size=43888863; Hash="e7aee9843f0013c33b01dc45de59ae3d2a83e3861902b6aec56618ff26796d03" },
    @{ Name="source119-sendai-recap-part3-ryu-dessert-retentionfix-v2.mp4"; Size=72508948; Hash="8f83cb79342477b1b7abb3b2a3d6e5d396362d50a2a0ccb52e87d8fa16d5bc06" }
)

if (-not $ProjectRoot) {
    $configPath = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater\config.json"
    if (Test-Path -LiteralPath $configPath -PathType Leaf) {
        $config = Get-Content -LiteralPath $configPath -Raw | ConvertFrom-Json
        if ($config.PSObject.Properties["mainRepoPath"]) {
            $ProjectRoot = [string]$config.mainRepoPath
        }
    }
}
if (-not $ProjectRoot) {
    $candidate = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
    if (Test-Path -LiteralPath (Join-Path $candidate "docker-compose.yml")) {
        $ProjectRoot = $candidate
    } else {
        $ProjectRoot = (Get-Location).Path
    }
}
$ProjectRoot = [IO.Path]::GetFullPath($ProjectRoot)
if (-not (Test-Path -LiteralPath (Join-Path $ProjectRoot "docker-compose.yml") -PathType Leaf)) {
    throw "Cannot locate the Content Platform. Pass -ProjectRoot 'C:\path\to\content-intelligence-platform'."
}
if (-not $GeneratedRoot) {
    $GeneratedRoot = "generated"
    $envPath = Join-Path $ProjectRoot ".env"
    if (Test-Path -LiteralPath $envPath) {
        foreach ($line in (Get-Content -LiteralPath $envPath)) {
            $line = $line.Trim()
            if ($line -match '^CONTENT_PLATFORM_GENERATED_HOST_PATH\s*=(.*)$') {
                $GeneratedRoot = $Matches[1].Trim().Trim([char]34).Trim([char]39)
                break
            }
        }
    }
}
if (-not $GeneratedRoot -or $GeneratedRoot.Contains('$')) {
    throw "Generated path has unresolved variables; supply -GeneratedRoot with an absolute Windows path."
}
$GeneratedRoot = [Environment]::ExpandEnvironmentVariables($GeneratedRoot)
if (-not [IO.Path]::IsPathRooted($GeneratedRoot)) {
    $GeneratedRoot = Join-Path $ProjectRoot $GeneratedRoot
}
$destination = Join-Path ([IO.Path]::GetFullPath($GeneratedRoot)) "videos"

# Verify ALL present files before any write. Copy only matching MP4s; never overwrite different data.
$ready = @()
$missing = @()
foreach ($file in $files) {
    $source = Join-Path $SourceDirectory $file.Name
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
        $missing += $file.Name
        continue
    }
    if ((Get-Item -LiteralPath $source).Length -ne $file.Size) {
        throw "Unexpected file length for $($file.Name); download again."
    }
    if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant() -ne $file.Hash) {
        throw "SHA256 mismatch for $($file.Name); nothing imported. Download again."
    }
    $ready += $file
}
if ($ready.Count -eq 0) {
    throw "No matching MP4s found in $SourceDirectory. Download the individual MP4s, not the ZIP."
}

New-Item -ItemType Directory -Force -Path $destination | Out-Null
foreach ($file in $ready) {
    $source = Join-Path $SourceDirectory $file.Name
    $target = Join-Path $destination $file.Name
    if (Test-Path -LiteralPath $target) {
        if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -eq $file.Hash) {
            Write-Host "Already verified: $target"
            continue
        }
        throw "Existing different file; refusing to overwrite: $target"
    }
    $partial = Join-Path $destination (".$($file.Name).$([guid]::NewGuid().ToString('N')).partial")
    try {
        Copy-Item -LiteralPath $source -Destination $partial
        if ((Get-FileHash -LiteralPath $partial -Algorithm SHA256).Hash.ToLowerInvariant() -ne $file.Hash) {
            throw "Verification failed after copying $($file.Name)."
        }
        [IO.File]::Move($partial, $target)
        Write-Host "IMPORTED: $target"
    } finally {
        if (Test-Path -LiteralPath $partial) { Remove-Item -LiteralPath $partial -Force }
    }
}
foreach ($name in $missing) { Write-Host "Not downloaded (skipped): $name" }
Write-Host "Open videos in File Explorer: $destination"
