$ErrorActionPreference = "Stop"

. "$PSScriptRoot\event_parser.ps1"
. "$PSScriptRoot\event_normalizer.ps1"

$outputPath = "C:\EdrSim\Logs\telemetry.jsonl"
$statePath = "C:\EdrSim\State\collector-state.json"
$tempPath = "$outputPath.tmp"

$utf8 = New-Object System.Text.UTF8Encoding($false)

$start = Get-Date

$sources = @(
    @{
        Name = "Sysmon"
        LogName = "Microsoft-Windows-Sysmon/Operational"
        Ids = @(1,3,4,5,11,12,13,14,16,22)
    },
    @{
        Name = "Windows Security"
        LogName = "Security"
        Ids = @(4624,4625,4634,4672,4688,4689,4719,4720,4732,5156,5157)
    }
)

# Load existing dataset
$existingLines = @(
    Get-Content $outputPath -Encoding UTF8
)

$existing = @(
    $existingLines | ForEach-Object {
        $_ | ConvertFrom-Json
    }
)

$seen = @{}
$checkpoints = @{}
$newLines = New-Object 'System.Collections.Generic.List[string]'

foreach ($record in $existing) {

    $key = "$($record.hostname)|$($record.channel)|$($record.record_id)"

    if ($seen.ContainsKey($key)) {
        throw "Duplicate already exists in dataset: $key"
    }

    $seen[$key] = $true

    $channel = $record.channel
    $rid = [long]$record.record_id

    if (-not $checkpoints.ContainsKey($channel) -or
        $rid -gt $checkpoints[$channel]) {

        $checkpoints[$channel] = $rid
    }
}

$duplicatesSkipped = 0

Write-Host "========================================"
Write-Host " Project 25 - Incremental Collector"
Write-Host " Version 2.0"
Write-Host "========================================"
Write-Host "Existing records: $($existing.Count)"

foreach ($source in $sources) {

    $channel = $source.LogName

    if (-not $checkpoints.ContainsKey($channel)) {
        throw "Missing initial checkpoint for $channel"
    }

    $lastId = [long]$checkpoints[$channel]

    Write-Host ""
    Write-Host "Source: $($source.Name)"
    Write-Host "Previous checkpoint: $lastId"

    # Check log boundaries
    $latest = Get-WinEvent -LogName $channel -MaxEvents 1

    $oldest = Get-WinEvent -LogName $channel `
        -Oldest -MaxEvents 1

    if ($latest.RecordId -lt $lastId) {
        throw "Possible event log reset: $channel"
    }

    if ($oldest.RecordId -gt ($lastId + 1)) {
        throw "Possible event log retention gap: $channel"
    }

    # Build event ID filter
    $idFilter = (
        $source.Ids | ForEach-Object {
            "EventID=$_"
        }
    ) -join " or "

    $xpath = "*[System[(EventRecordID > $lastId) and ($idFilter)]]"

    $events = @()

    try {
        $events = @(
            Get-WinEvent -LogName $channel `
                -FilterXPath $xpath `
                -Oldest -ErrorAction Stop
        )
    }
    catch {
        if ($_.FullyQualifiedErrorId -notlike "NoMatchingEventsFound*") {
            throw
        }
    }

    $added = 0

    foreach ($eventRecord in $events) {

        $normalized = Convert-ToNormalizedEvent `
            -Event $eventRecord

        $key = "$($normalized.hostname)|$($normalized.channel)|$($normalized.record_id)"

        if ($seen.ContainsKey($key)) {
            $duplicatesSkipped++
            continue
        }

        $line = $normalized |
            ConvertTo-Json -Depth 8 -Compress

        $newLines.Add($line)
        $seen[$key] = $true

        if ($normalized.record_id -gt $checkpoints[$channel]) {
            $checkpoints[$channel] = [long]$normalized.record_id
        }

        $added++
    }

    Write-Host "New records: $added"
    Write-Host "Updated checkpoint: $($checkpoints[$channel])"
}

# Save updated dataset only after successful collection
if ($newLines.Count -gt 0) {

    $allLines = @($existingLines) + @($newLines.ToArray())

    [System.IO.File]::WriteAllLines(
        $tempPath,
        [string[]]$allLines,
        $utf8
    )

    [System.IO.File]::Replace(
        $tempPath,
        $outputPath,
        "$outputPath.previous"
    )
}

# Update checkpoint state
$state = [ordered]@{
    schema_version = "1.0"
    hostname       = $env:COMPUTERNAME
    updated_at     = (Get-Date).ToUniversalTime().ToString("o")
    channels       = [ordered]@{}
}

foreach ($channel in $checkpoints.Keys) {

    $state.channels[$channel] = [ordered]@{
        last_record_id = [long]$checkpoints[$channel]
    }
}

$state | ConvertTo-Json -Depth 6 |
Set-Content $statePath -Encoding UTF8

$duration = ((Get-Date) - $start).TotalSeconds

Write-Host ""
Write-Host "========================================"
Write-Host " Incremental Collection Summary"
Write-Host "========================================"
Write-Host "Previous records   : $($existing.Count)"
Write-Host "New records        : $($newLines.Count)"
Write-Host "Duplicates skipped : $duplicatesSkipped"
Write-Host "Total records      : $($existing.Count + $newLines.Count)"
Write-Host "Duration           : $duration seconds"
Write-Host "Status             : SUCCESS" -ForegroundColor Green
Write-Host "========================================"
