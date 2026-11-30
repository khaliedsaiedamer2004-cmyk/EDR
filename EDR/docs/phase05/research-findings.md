# Project 25 - Telemetry Research Findings

## RF-01: Registry Operation Representation

PowerShell registry rename operations were observed
as creation, value assignment and deletion events.

Dedicated Sysmon Event ID 14 was not observed in
the two controlled rename experiments.

This finding supports the need for multi-event
behavioral correlation.

## RF-02: Incomplete Network Process Attribution

Sysmon network event Record ID 498 contained
valid source and destination network information.

However, Image and User were unavailable, and
ProcessGuid contained an all-zero identifier.

The underlying cause was not established.

## RF-03: Timestamp Inconsistency

Differences were observed between Windows event
timestamps and Sysmon payload timestamps.

Network Record ID 498 showed a difference of
approximately 52.37 seconds.

DNS Record ID 505 showed a difference of
approximately 5.72 seconds.

Both timestamp representations were preserved.

## Experimental Limitations

The observations do not demonstrate EDR evasion.

Tests were conducted using benign activities in
an isolated two-VM laboratory.

The results are specific to the tested configuration.

The local HTTP policy service is not a complete
enterprise egress proxy implementation.
