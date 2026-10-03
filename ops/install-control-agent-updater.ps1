param(
    [int]$IntervalMinutes = 2,
    [string]$TaskName = "ContentPlatformControlAgentUpdater"
)

$ErrorActionPreference = "Stop"

if ($IntervalMinutes -lt 1 -or $IntervalMinutes -gt 60) {
    throw "IntervalMinutes must be between 1 and 60."
}

$repoRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
$envFile = Join-Path $repoRoot ".env"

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
    throw "Could not determine the updater branch."
}

$installRoot = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater"
$bootstrapTarget = Join-Path $installRoot "control-agent-updater-bootstrap.ps1"
$configPath = Join-Path $installRoot "config.json"
$sourceBootstrap = Join-Path $PSScriptRoot "control-agent-updater-bootstrap.ps1"

New-Item -ItemType Directory -Force -Path $installRoot | Out-Null
Copy-Item -LiteralPath $sourceBootstrap -Destination $bootstrapTarget -Force

$config = @{
    mainRepoPath = $repoRoot
    branch = $branch
}
$config | ConvertTo-Json | Set-Content -LiteralPath $configPath -Encoding UTF8

$identity = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$actionArguments = (
    "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File " +
    "`"" + $bootstrapTarget + "`" " +
    "-ConfigPath " +
    "`"" + $configPath + "`""
)

$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $actionArguments
$logonTrigger = New-ScheduledTaskTrigger -AtLogOn -User $identity
$repeatTrigger = New-ScheduledTaskTrigger `
    -Once `
    -At ((Get-Date).AddMinutes(1)) `
    -RepetitionInterval (New-TimeSpan -Minutes $IntervalMinutes) `
    -RepetitionDuration (New-TimeSpan -Days 3650)

$principal = New-ScheduledTaskPrincipal `
    -UserId $identity `
    -LogonType Interactive `
    -RunLevel Limited

$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 30)

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $action `
    -Trigger @($logonTrigger, $repeatTrigger) `
    -Principal $principal `
    -Settings $settings `
    -Description "Checks for an explicit Content Platform update request; Git fetch/build runs only when requested." `
    -Force | Out-Null

Start-ScheduledTask -TaskName $TaskName

Write-Host "Installed scheduled task: $TaskName"
Write-Host "Branch: $branch"
Write-Host "Deployment clone/logs: $installRoot"
Write-Host "Hidden request watcher will run at logon and every $IntervalMinutes minute(s)."
Write-Host "It performs no Git fetch/build unless an explicit update request exists."
