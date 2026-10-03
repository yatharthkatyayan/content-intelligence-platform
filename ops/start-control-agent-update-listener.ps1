param(
    [int]$PollSeconds = 2,
    [string]$ConfigPath = ""
)

$ErrorActionPreference = "Stop"

if ($PollSeconds -lt 1 -or $PollSeconds -gt 60) {
    throw "PollSeconds must be between 1 and 60."
}

$stateRoot = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater"
if (-not $ConfigPath) {
    $ConfigPath = Join-Path $stateRoot "config.json"
}

$bootstrapPath = Join-Path $stateRoot "control-agent-updater-bootstrap.ps1"
$requestPath = Join-Path $stateRoot "update-request.json"
$stopPath = Join-Path $stateRoot "listener-stop.request"
$heartbeatPath = Join-Path $stateRoot "listener-heartbeat.json"
$logRoot = Join-Path $stateRoot "logs"
$logFile = Join-Path $logRoot "listener.log"
$legacyTaskName = "ContentPlatformControlAgentUpdater"

New-Item -ItemType Directory -Force -Path $stateRoot, $logRoot | Out-Null

if (-not (Test-Path -LiteralPath $ConfigPath)) {
    throw "Updater config not found: $ConfigPath"
}
if (-not (Test-Path -LiteralPath $bootstrapPath)) {
    throw "Updater bootstrap not found: $bootstrapPath"
}

# The manual listener supersedes the old scheduled watcher. Remove it
# defensively whenever a work session starts.
$legacyTask = Get-ScheduledTask -TaskName $legacyTaskName -ErrorAction SilentlyContinue
if ($legacyTask) {
    Unregister-ScheduledTask -TaskName $legacyTaskName -Confirm:$false
}

if (Test-Path -LiteralPath $stopPath) {
    Remove-Item -LiteralPath $stopPath -Force
}

function Write-ListenerLog {
    param([string]$Message)
    $line = "{0:u} {1}" -f (Get-Date), $Message
    Add-Content -LiteralPath $logFile -Value $line -Encoding UTF8
}

function Write-Heartbeat {
    $payload = @{
        pid = $PID
        startedBy = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
        updatedAtEpoch = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
        pollSeconds = $PollSeconds
        status = "LISTENING"
    }
    $payload |
        ConvertTo-Json |
        Set-Content -LiteralPath $heartbeatPath -Encoding UTF8
}

$lastFailedRequestWriteUtc = $null

Write-ListenerLog "manual update listener started pid=$PID pollSeconds=$PollSeconds"
Write-Host ""
Write-Host "Content Platform update listener is RUNNING."
Write-Host "Keep this PowerShell window open while ChatGPT is actively working."
Write-Host "No Git fetch/build occurs until ChatGPT explicitly requests an update."
Write-Host "Press Ctrl+C to stop, or ChatGPT can send a listener-stop request."
Write-Host ""

try {
    while ($true) {
        Write-Heartbeat

        if (Test-Path -LiteralPath $stopPath) {
            Write-ListenerLog "stop request received"
            Write-Host "Stop request received. Closing Content Platform update listener."
            break
        }

        if (Test-Path -LiteralPath $requestPath) {
            $requestItem = Get-Item -LiteralPath $requestPath
            $requestWriteUtc = $requestItem.LastWriteTimeUtc

            if (
                $null -eq $lastFailedRequestWriteUtc -or
                $requestWriteUtc -ne $lastFailedRequestWriteUtc
            ) {
                Write-Host "Explicit platform update request detected."
                Write-ListenerLog "processing explicit update request"

                try {
                    & $bootstrapPath -ConfigPath $ConfigPath
                    if ($LASTEXITCODE -ne 0) {
                        throw "Updater bootstrap exited with code $LASTEXITCODE"
                    }
                    $lastFailedRequestWriteUtc = $null
                    Write-ListenerLog "explicit update request completed"
                    Write-Host "Platform update completed. Listener remains active."
                }
                catch {
                    $lastFailedRequestWriteUtc = $requestWriteUtc
                    Write-ListenerLog ("update request failed: " + $_.Exception.Message)
                    Write-Warning (
                        "Platform update failed. The same request will not be " +
                        "retried until ChatGPT sends a new explicit request."
                    )
                }
            }
        }

        Start-Sleep -Seconds $PollSeconds
    }
}
finally {
    if (Test-Path -LiteralPath $heartbeatPath) {
        Remove-Item -LiteralPath $heartbeatPath -Force
    }
    if (Test-Path -LiteralPath $stopPath) {
        Remove-Item -LiteralPath $stopPath -Force
    }
    Write-ListenerLog "manual update listener stopped pid=$PID"
}
