param(
    [ValidateRange(1, 10000)]
    [int]$MaxEventsPerSource = 100,

    [string]$OutputPath = "C:\EdrSim\Logs\telemetry.jsonl"
)

$ErrorActionPreference = "Stop"

# Load helper functions
. "$PSScriptRoot\event_parser.ps1"
. "$PSScriptRoot\event_normalizer.ps1"

# Define telemetry sources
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

$records = New-Object 'System.Collections.Generic.List[object]'
$totalErrors = 0
$collectionStart = Get-Date

Write-Host ""
Write-Host "========================================"
Write-Host " Project 25 - Telemetry Collector"
Write-Host " Version 1.0 - Batch Collection"
Write-Host "========================================"
Write-Host "Hostname: $env:COMPUTERNAME"
Write-Host "Collection started: $collectionStart"
Write-Host ""

foreach ($source in $sources) {

    Write-Host "Collecting: $($source.Name)" -ForegroundColor Cyan

    $sourceCount = 0

    try {

        $events = Get-WinEvent -FilterHashtable @{
            LogName = $source.LogName
            Id = $source.Ids
        } -MaxEvents $MaxEventsPerSource -ErrorAction Stop

        foreach ($eventRecord in $events) {

            try {
                $normalized = Convert-ToNormalizedEvent -Event $eventRecord

                $records.Add($normalized)
                $sourceCount++
            }
            catch {
                $totalErrors++

                Write-Warning "Normalization failed for record $($eventRecord.RecordId): $($_.Exception.Message)"
            }
        }
    }
    catch {

        if ($_.FullyQualifiedErrorId -like "NoMatchingEventsFound*") {
            Write-Host "No matching events found."
        }
        else {
            $totalErrors++
            Write-Warning "Collection failed: $($_.Exception.Message)"
        }
    }

    Write-Host "Collected: $sourceCount events"
    Write-Host ""
}

# Do not replace existing output with an incomplete collection
if ($totalErrors -gt 0 -or $records.Count -eq 0) {
    throw "Collection incomplete or empty. Existing output preserved."
}

# Ensure output directory exists
$outputDirectory = Split-Path -Parent $OutputPath

New-Item -ItemType Directory `
    -Path $outputDirectory -Force | Out-Null

# Convert each record into one JSON line
$jsonLines = @(
    $records |
    Sort-Object timestamp, channel, record_id |
    ForEach-Object {
        $_ | ConvertTo-Json -Depth 8 -Compress
    }
)

# Write UTF-8 JSONL without BOM
$utf8 = New-Object System.Text.UTF8Encoding($false)

[System.IO.File]::WriteAllLines(
    $OutputPath,
    [string[]]$jsonLines,
    $utf8
)

$collectionEnd = Get-Date
$duration = ($collectionEnd - $collectionStart).TotalSeconds

Write-Host "========================================"
Write-Host " Collection Summary"
Write-Host "========================================"
Write-Host "Total records : $($records.Count)"
Write-Host "Total errors  : $totalErrors"
Write-Host "Duration      : $duration seconds"
Write-Host "Output        : $OutputPath"
Write-Host "Status        : SUCCESS" -ForegroundColor Green
Write-Host "========================================"
