
# Phase 05 - Windows Telemetry Collection

## 1. Objective

Implement a structured Windows telemetry collection
pipeline for subsequent security event analysis,
behavioral correlation, and detection engineering.

## 2. Laboratory Environment

- Windows 10 endpoint: VIP-WKS01
- Windows IP address: 10.10.250.20
- Kali Linux IP address: 10.10.250.5
- Network: Isolated VirtualBox Internal Network
- Telemetry sources: Sysmon and Windows Security
- Sysmon version: 15.22
- Collector version: 2.0
- Normalized schema version: 1.0

## 3. Implemented Components

- Windows audit policy configuration
- Custom Sysmon configuration
- PowerShell event parser
- Event normalization component
- Batch telemetry collector
- Incremental telemetry collector
- Persistent JSONL storage
- Per-channel collection checkpoints
- Duplicate prevention
- Controlled benign activity experiments
- Experimental ground truth dataset
- SHA256 integrity verification
- Independent Python dataset validator

## 4. Experimental Dataset

Total records: 342

Source distribution:

- Sysmon: 186
- Windows Security: 156

Dataset SHA256:

2a1bdf0099a2bdb280d139548e26312c04169804ecacbb7ed92f0c38bb333648

## 5. Experimental Test Results

- Total controlled test cases: 8
- Fully passed: 6
- Partially passed: 2
- Full pass rate: 75%
- Completely failed cases: 0

The full pass rate represents telemetry test
acceptance, not threat detection accuracy.

## 6. Dataset Validation

- Required schema fields: 19
- Missing required fields: 0
- Numeric data type errors: 0
- Timestamp parsing errors: 0
- Duplicate records: 0
- Unique ground truth test identifiers: 8
- Missing ground truth targets: 0

Final collection checkpoints:

- Sysmon: 505
- Windows Security: 6648

## 7. Research Findings

### RF-01: Registry Operation Representation

Controlled PowerShell registry rename operations
were represented by creation, value assignment,
and deletion events.

Dedicated Sysmon Event ID 14 was not observed.

### RF-02: Incomplete Network Process Attribution

- Total network events: 9
- Fully attributed events: 7
- Incomplete attribution events: 2
- Attribution completeness: 77.78%

### RF-03: Timestamp Discrepancies

- Analyzed Sysmon events: 186
- Minimum absolute difference: 0.000629 seconds
- Mean absolute difference: 2.088293 seconds
- Maximum absolute difference: 52.373516 seconds
- Differences above one second: 22
- Differences above five seconds: 17

All nine network connection events appeared among
the nine largest timestamp discrepancies.

## 8. Data Transfer and Integrity

The Windows export package was transferred using
a temporary VirtualBox shared folder.

SHA256 verification and archive validation were
performed before dataset integration.

The temporary shared folder was removed after
the transfer, as confirmed by the operator.

## 9. Limitations

- The controlled activities are benign.
- The findings do not demonstrate EDR evasion.
- The dataset does not independently establish
  threat detection accuracy.
- The collector uses incremental batch processing.
- Continuous real-time collection is not validated.
- Event log reset recovery is not fully validated.
- Missing process attribution remains unresolved.
- Timestamp discrepancies remain unresolved.
- The local HTTP policy service is not a complete
  enterprise egress proxy.
- The implementation is a custom two-VM laboratory
  adaptation, not a verified equivalent of all
  original course-provided infrastructure.

## 10. Next Phase

Phase 06 - EDR Detection Engine

The validated Windows telemetry dataset will be
used to develop and test event matching,
rule evaluation, alert generation, and
behavioral correlation.
