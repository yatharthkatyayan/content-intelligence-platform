param(
    [string]$TaskName = "ContentPlatformControlAgentUpdater",
    [switch]$RemoveDeploymentClone
)

$ErrorActionPreference = "Stop"

$installRoot = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater"
$stopPath = Join-Path $installRoot "listener-stop.request"

$task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($task) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "Removed legacy scheduled task: $TaskName"
}
else {
    Write-Host "Legacy scheduled task is not installed."
}

if (Test-Path -LiteralPath $installRoot) {
    Set-Content -LiteralPath $stopPath -Value "stop" -Encoding ASCII
    Write-Host "Requested any running manual update listener to stop."
}

if ($RemoveDeploymentClone) {
    Start-Sleep -Seconds 3
    if (Test-Path -LiteralPath $installRoot) {
        Remove-Item -LiteralPath $installRoot -Recurse -Force
        Write-Host "Removed updater state: $installRoot"
    }
}
