# Reproduce Sendai recap visual-only retention fixes directly inside the existing local media worker.
# Run from your Content Platform repo: powershell -ExecutionPolicy Bypass -File .\ops\render-sendai-recap-retentionfix.ps1
[CmdletBinding()]
param([string]$ProjectRoot = "", [string]$GeneratedRoot = "")
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Get-Root([string]$Explicit) {
    if ($Explicit) { return [IO.Path]::GetFullPath($Explicit) }
    $parent = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
    if (Test-Path -LiteralPath (Join-Path $parent "docker-compose.yml")) { return $parent }
    $cfg = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater\config.json"
    if (Test-Path -LiteralPath $cfg) {
        $settings = Get-Content -LiteralPath $cfg -Raw | ConvertFrom-Json
        if ($settings.mainRepoPath) { return [IO.Path]::GetFullPath([string]$settings.mainRepoPath) }
    }
    throw "Supply -ProjectRoot pointing to your Content Platform project."
}
function Get-Generated([string]$Root, [string]$Explicit) {
    $value = $Explicit
    if (-not $value) {
        $value = "generated"
        $envfile = Join-Path $Root ".env"
        if (Test-Path -LiteralPath $envfile) {
            foreach ($line in (Get-Content -LiteralPath $envfile)) {
                if ($line -match '^\s*CONTENT_PLATFORM_GENERATED_HOST_PATH\s*=\s*(.*?)\s*$') {
                    $value = $Matches[1].Trim().Trim([char]34).Trim([char]39)
                    break
                }
            }
        }
    }
    if (-not $value -or $value.Contains('$')) { throw "Unresolved generated path. Supply -GeneratedRoot." }
    $value = [Environment]::ExpandEnvironmentVariables($value)
    if ([IO.Path]::IsPathRooted($value)) { return [IO.Path]::GetFullPath($value) }
    return [IO.Path]::GetFullPath((Join-Path $Root $value))
}
function Check-Exit([string]$Step) {
    if ($LASTEXITCODE -ne 0) { throw "$Step failed, exit $LASTEXITCODE." }
}
function Get-Filter([int]$Part, [string]$Grade) {
    $font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    $sharp = if ($Part -eq 2) { "0.65" } else { "0.6" }
    return ($Grade + ",unsharp=5:5:$($sharp):5:5:0.0" +
      ",drawbox=x=26:y=22:w=200:h=46:color=black@0.48:t=fill" +
      ",drawbox=x=26:y=74:w=150:h=42:color=black@0.35:t=fill" +
      ",drawtext=fontfile=" + $font + ":text='SENDAI RECAP':x=42:y=31:fontsize=22:fontcolor=white:shadowx=2:shadowy=2" +
      ",drawtext=fontfile=" + $font + ":text='PART $Part / 6':x=42:y=82:fontsize=24:fontcolor=white:shadowx=2:shadowy=2")
}
function Get-Part3Filter([string]$Finish) {
    $regions = @(@(0,122.309833),@(122.434958,122.560083),@(122.685208,130.985167),@(132.570083,134.864042))
    $steps = New-Object 'System.Collections.Generic.List[string]'
    for ($i=0;$i -lt $regions.Count;$i++) {
        $start = $regions[$i][0].ToString([Globalization.CultureInfo]::InvariantCulture)
        $end = $regions[$i][1].ToString([Globalization.CultureInfo]::InvariantCulture)
        $steps.Add("[0:v]trim=start=$start" + ":end=$end,setpts=PTS-STARTPTS[v$i]")
        $steps.Add("[0:a]atrim=start=$start" + ":end=$end,asetpts=PTS-STARTPTS[a$i]")
    }
    $steps.Add("[v0][a0][v1][a1][v2][a2][v3][a3]concat=n=4:v=1:a=1[rv][ra]")
    $steps.Add("[rv]" + $Finish + "[vout]")
    return ($steps -join ";")
}

$project = Get-Root -Explicit $ProjectRoot
if (-not (Test-Path -LiteralPath (Join-Path $project "docker-compose.yml"))) { throw "Project root is invalid." }
$generated = Get-Generated -Root $project -Explicit $GeneratedRoot
$videos = Join-Path $generated "videos"
if (-not (Test-Path -LiteralPath $videos -PathType Container)) { throw "Missing local generated/videos: $videos" }
$state = & docker inspect --format '{{.State.Running}}' content-platform-media-worker 2>&1
Check-Exit "Media worker status"
if (($state | Out-String).Trim() -ne "true") { throw "content-platform-media-worker is not running." }
$runningCommands = & docker top content-platform-media-worker -eo args 2>&1
Check-Exit "Media worker process check"
if (($runningCommands | Out-String) -match '(?m)(^|\s)(/usr/bin/)?ffmpeg(\s|$)') { throw "Another FFmpeg job is active. Wait until the serialized media queue is idle before running visual fixes." }

$jobs = @(
    @{Part=1;Input="source119-sendai-recap-part1-native-square-first-review-v3.mp4";Hash="8b7985850b1403d6b2d3346a557e16fbd6b7a5ef405ab8e586eff0b002852113";Output="source119-sendai-recap-part1-native-square-retentionfix-v4.mp4";Grade="eq=contrast=1.08:saturation=1.15:brightness=0.01:gamma=1.02";Duration=120.45},
    @{Part=2;Input="source119-sendai-recap-part2-uro-and-fujiwara-first-review-v1.mp4";Hash="9953cc7d8ae69f59c82d3661a2ca9c082fa5cf7b41a91c89fea672674ed156b4";Output="source119-sendai-recap-part2-uro-and-fujiwara-retentionfix-v2.mp4";Grade="eq=contrast=1.07:saturation=1.18:brightness=0.025:gamma=1.04";Duration=88.30},
    @{Part=3;Input="source119-sendai-recap-part3-ryu-dessert-first-review-v1.mp4";Hash="3cb98170180876ee3ae12fdccd5c71719b83eb1773fcc145691315d704026557";Output="source119-sendai-recap-part3-ryu-dessert-retentionfix-v2.mp4";Grade="eq=contrast=1.07:saturation=1.12:brightness=0.015:gamma=1.03";Duration=130.07}
)
# Fail before rendering if any exact local source is absent or has changed.
foreach ($job in $jobs) {
    $source = Join-Path $videos $job.Input
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "Missing original local render: $source" }
    $hash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($hash -ne $job.Hash) { throw "Hash mismatch: $source. Refusing to edit a different source." }
}
$work = Join-Path $generated ".sendai-recap-finish"
New-Item -ItemType Directory -Path $work -Force | Out-Null
foreach ($job in $jobs) {
    $target = Join-Path $videos $job.Output
    if (Test-Path -LiteralPath $target) { Write-Host "Output exists; not overwriting: $target"; continue }
    $filterFile = "recap-part$($job.Part)-finish.txt"
    $filterPath = Join-Path $work $filterFile
    $tempName = ".$($job.Output).working.mp4"
    $tempPath = Join-Path $videos $tempName
    if (Test-Path -LiteralPath $tempPath) { throw "Stale partial output requires inspection: $tempPath" }
    $filter = Get-Filter -Part $job.Part -Grade $job.Grade
    if ($job.Part -eq 3) { $filter = Get-Part3Filter -Finish $filter }
    [IO.File]::WriteAllText($filterPath, $filter, [System.Text.UTF8Encoding]::new($false))
    try {
        Write-Host "Rendering locally: Part $($job.Part) to $target"
        $workerInput = "/app/generated/videos/$($job.Input)"
        $workerOutput = "/app/generated/videos/$tempName"
        $workerFilter = "/app/generated/.sendai-recap-finish/$filterFile"
        $argv = @("exec","content-platform-media-worker","ffmpeg","-hide_banner","-loglevel","error","-nostdin","-y","-i",$workerInput)
        if ($job.Part -eq 3) {
            $argv += @("-filter_complex_script",$workerFilter,"-map","[vout]","-map","[ra]")
        } else {
            $argv += @("-filter_script:v",$workerFilter,"-map","0:v:0","-map","0:a:0")
        }
        $argv += @("-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",$workerOutput)
        & docker @argv
        Check-Exit "Part $($job.Part) render"
        $probeText = & docker exec content-platform-media-worker ffprobe -v error -show_entries 'format=duration:stream=codec_type,width,height' -of json $workerOutput
        Check-Exit "Part $($job.Part) probe"
        $probe = ($probeText | Out-String | ConvertFrom-Json)
        $duration = [double]::Parse([string]$probe.format.duration,[Globalization.CultureInfo]::InvariantCulture)
        $vstreams = @($probe.streams | Where-Object { $_.codec_type -eq "video" })
        $astreams = @($probe.streams | Where-Object { $_.codec_type -eq "audio" })
        if ($vstreams.Count -ne 1 -or $astreams.Count -ne 1 -or $vstreams[0].width -ne 1080 -or $vstreams[0].height -ne 1080 -or [Math]::Abs($duration - [double]$job.Duration) -gt 2 -or (Get-Item -LiteralPath $tempPath).Length -lt 1000000) {
            throw "Part $($job.Part) output failed 1080-square/audio/duration validation."
        }
        [IO.File]::Move($tempPath,$target)
        Write-Host "VERIFIED local MP4: $target ($([Math]::Round($duration,2)) sec)"
    } finally {
        if (Test-Path -LiteralPath $filterPath) { Remove-Item -LiteralPath $filterPath -Force }
    }
}
Write-Host "All three local revision files are accessible in File Explorer: $videos"
Write-Host "Review copies only; no YouTube upload/publication/QA promotion performed."
