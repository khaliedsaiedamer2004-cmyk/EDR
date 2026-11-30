function Convert-ToNormalizedEvent {
    param(
        [Parameter(Mandatory = $true)]
        $Event
    )

    $data = Get-EventDataMap -Event $Event

    $source = "Unknown"
    $eventType = "unknown"

    $processId = $null
    $processGuid = $null
    $image = $null
    $commandLine = $null
    $parentImage = $null
    $user = $null

    if ($Event.LogName -eq "Microsoft-Windows-Sysmon/Operational") {

        $source = "Sysmon"

        switch ($Event.Id) {
            1  { $eventType = "process_creation" }
            3  { $eventType = "network_connection" }
            4  { $eventType = "service_state_change" }
            5  { $eventType = "process_termination" }
            11 { $eventType = "file_creation" }
            12 { $eventType = "registry_object_activity" }
            13 { $eventType = "registry_value_set" }
            14 { $eventType = "registry_rename" }
            16 { $eventType = "configuration_change" }
            22 { $eventType = "dns_query" }
        }

        $processId = Convert-ToNullableInteger $data["ProcessId"]
        $processGuid = Convert-ToNullableString $data["ProcessGuid"]
        $image = Convert-ToNullableString $data["Image"]
        $commandLine = Convert-ToNullableString $data["CommandLine"]
        $parentImage = Convert-ToNullableString $data["ParentImage"]
        $user = Convert-ToNullableString $data["User"]

        if ($image -eq "<unknown process>") {
            $image = $null
        }

        if ($processGuid -eq "{00000000-0000-0000-0000-000000000000}") {
            $processGuid = $null
        }

    }
    elseif ($Event.LogName -eq "Security") {

        $source = "Windows Security"

        switch ($Event.Id) {
            4624 { $eventType = "successful_logon" }
            4625 { $eventType = "failed_logon" }
            4634 { $eventType = "logoff" }
            4672 { $eventType = "special_privileges" }
            4688 { $eventType = "process_creation" }
            4689 { $eventType = "process_termination" }
            4719 { $eventType = "audit_policy_change" }
            4720 { $eventType = "account_creation" }
            4732 { $eventType = "group_membership_change" }
            5156 { $eventType = "connection_permitted" }
            5157 { $eventType = "connection_blocked" }
        }

        if ($Event.Id -eq 4688) {
            $processId = Convert-ToNullableInteger $data["NewProcessId"]
            $image = Convert-ToNullableString $data["NewProcessName"]
            $parentImage = Convert-ToNullableString $data["ParentProcessName"]
        }
        else {
            $processId = Convert-ToNullableInteger $data["ProcessId"]
            $image = Convert-ToNullableString $data["ProcessName"]

            if (-not $image) {
                $image = Convert-ToNullableString $data["Application"]
            }
        }

        $commandLine = Convert-ToNullableString $data["CommandLine"]

        if ($Event.Id -in @(4624,4625,4634)) {
            $user = Convert-ToNullableString $data["TargetUserName"]
        }
        else {
            $user = Convert-ToNullableString $data["SubjectUserName"]
        }
    }

    $sourceIp = Convert-ToNullableString $data["SourceIp"]

    if (-not $sourceIp) {
        $sourceIp = Convert-ToNullableString $data["SourceAddress"]
    }

    if (-not $sourceIp) {
        $sourceIp = Convert-ToNullableString $data["IpAddress"]
    }

    $destinationIp = Convert-ToNullableString $data["DestinationIp"]

    if (-not $destinationIp) {
        $destinationIp = Convert-ToNullableString $data["DestAddress"]
    }

    $destinationPort = Convert-ToNullableInteger $data["DestinationPort"]

    if ($null -eq $destinationPort) {
        $destinationPort = Convert-ToNullableInteger $data["DestPort"]
    }

    return [PSCustomObject][ordered]@{
        schema_version   = "1.0"
        timestamp        = $Event.TimeCreated.ToUniversalTime().ToString("o")
        collected_at     = (Get-Date).ToUniversalTime().ToString("o")
        hostname         = $Event.MachineName
        source           = $source
        channel          = $Event.LogName
        event_id         = [int]$Event.Id
        record_id        = [long]$Event.RecordId
        event_type       = $eventType
        process_id       = $processId
        process_guid     = $processGuid
        image            = $image
        command_line     = $commandLine
        parent_image     = $parentImage
        user             = $user
        source_ip        = $sourceIp
        destination_ip   = $destinationIp
        destination_port = $destinationPort
        event_data       = $data
    }
}
