function Get-EventDataMap {
    param(
        [Parameter(Mandatory = $true)]
        $Event
    )

    [xml]$xml = $Event.ToXml()

    $data = @{}

    foreach ($field in $xml.Event.EventData.Data) {
        if ($field.Name) {
            $data[[string]$field.Name] = [string]$field.InnerText
        }
    }

    return $data
}

function Convert-ToNullableInteger {
    param($Value)

    if ($null -eq $Value -or
        [string]::IsNullOrWhiteSpace([string]$Value)) {
        return $null
    }

    try {
        if ([string]$Value -match '^0x[0-9a-fA-F]+$') {
            return [Convert]::ToInt64(
                ([string]$Value).Substring(2), 16
            )
        }

        return [long]$Value
    }
    catch {
        return $null
    }
}

function Convert-ToNullableString {
    param($Value)

    if ($null -eq $Value -or
        [string]::IsNullOrWhiteSpace([string]$Value) -or
        $Value -eq '-') {
        return $null
    }

    return [string]$Value
}
