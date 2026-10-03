param(
    [string]$TaskName = "ContentPlatformControlAgentUpdater",
    [switch]$RemoveDeploymentClone
)

$ErrorActionPreference = "Stop"

$task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($task) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "Removed scheduled task: $TaskName"
}
else {
    Write-Host "Scheduled task not found: $TaskName"
}

if ($RemoveDeploymentClone) {
    $installRoot = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater"
    if (Test-Path -LiteralPath $installRoot) {
        Remove-Item -LiteralPath $installRoot -Recurse -Force
        Write-Host "Removed updater state: $installRoot"
    }
}
