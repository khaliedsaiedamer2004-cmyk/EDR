# 04 — Phase 05: Windows telemetry collection and validation

## 05.1–05.4: prepare Windows sensors

On the Windows **guest**, run administrator Windows PowerShell. Create the original paths:

```powershell
$dirs = 'Config','Scripts','Logs','Exports','State','Tests','Backups','Transfer','Sysmon'
foreach ($d in $dirs) { New-Item -ItemType Directory -Force -Path "C:\EdrSim\$d" | Out-Null }
Get-Service EventLog, Winmgmt
$PSVersionTable.PSVersion
```

Use the owner-approved Sysmon 15.22 package (original observed version) obtained from a legitimate Microsoft Sysinternals source: https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon. Download on the host, verify provenance and record SHA256; transfer into the isolated guest. The historical binary hash was not captured in this handoff. Do not download arbitrary archived binaries. Place the appropriate binaries under `C:\EdrSim\Sysmon`.

Copy the committed `config/windows/sysmon-config.xml` to `C:\EdrSim\Config\sysmon-config.xml` using a temporary share or authorized offline transfer. If Sysmon is not installed, install on the lab guest:

```powershell
Set-Location C:\EdrSim\Sysmon
.\Sysmon64.exe -accepteula -i C:\EdrSim\Config\sysmon-config.xml
```

If already installed, update configuration instead:

```powershell
.\Sysmon64.exe -c C:\EdrSim\Config\sysmon-config.xml
Get-Service Sysmon64,EventLog
Get-WinEvent -ListLog 'Microsoft-Windows-Sysmon/Operational','Security' | Select-Object LogName,IsEnabled,RecordCount,MaximumSizeInBytes
```

The committed XML is canonical. It uses schema 4.91, SHA256, ProcessCreate/Terminate, NetworkConnect and DNS Query telemetry; FileCreate is scoped to `C:\EdrSim\`, RegistryEvent to `\Software\EdrSim`. This is not comprehensive filesystem or registry coverage. Original configured XML SHA256: `2560c7a361c731a4b12cb12cea860c7ece82ebb022dbb9477cc5b61dac024a63`.

Inspect and back up native auditing before changes:

```powershell
auditpol /get /category:*
auditpol /backup /file:C:\EdrSim\Configudit-policy-baseline.csv
```

For exact policy reproduction, obtain the original private `config/windows/audit-policy-configured.csv` from the owner. Review it against the guest OS and apply only to this dedicated guest, after backup:

```powershell
auditpol /restore /file:C:\EdrSim\Configudit-policy-configured.csv
auditpol /get /category:*
```

Original collection used Process Creation/Termination, logon, privilege, account/group management, credential validation, audit-policy change and Filtering Platform Connection auditing. Exact per-subcategory settings must come from the original CSV rather than assumptions. Enable command-line logging for process creation as originally configured:

```powershell
$path = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Audit'
New-Item -Path $path -Force | Out-Null
New-ItemProperty -Path $path -Name ProcessCreationIncludeCmdLine_Enabled -PropertyType DWord -Value 1 -Force | Out-Null
```

This can collect sensitive command lines. Keep logs private. Original baseline registry value was not separately backed up; record yours before altering it. Verify Security 4688 after a harmless process start. Log channels are circular; original Security maximum was 20 MiB and Sysmon 64 MiB. Record your retention settings and clock timezone; historical timestamps use UTC, guest timezones Cairo.

## 05.5–05.6: deploy the actual collectors

Transfer the four committed files from `collectors/windows/` into `C:\EdrSim\Scripts\`:

- `event_parser.ps1`
- `event_normalizer.ps1`
- `telemetry.ps1`
- `telemetry_incremental.ps1`

On guest PowerShell, inspect syntax and file hashes before running. Use process-scoped execution policy only if local reviewed scripts are blocked:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned -Force
Get-ChildItem C:\EdrSim\Scripts\*.ps1 | Get-FileHash -Algorithm SHA256
```

**Fresh collection only:** batch v1 replaces `C:\EdrSim\Logs	elemetry.jsonl` by default. Do not run it over the original frozen data. Run on a newly provisioned VM or after making a verified backup:

```powershell
& 'C:\EdrSim\Scripts	elemetry.ps1'
Copy-Item C:\EdrSim\Logs	elemetry.jsonl C:\EdrSim\Exports	elemetry-batch-v1.jsonl
```

Batch historically collected 100 selected records from each channel (200 total). Actual fresh counts vary. Normalize to 19 fields; original `event_data` preserved. Incremental v2 uses the existing dataset to derive per-channel checkpoints and appends unseen selected records; its state mirror is `C:\EdrSim\State\collector-state.json`. Use one writer. It requires a valid initial dataset from the current machine and channels. The original initial state had Sysmon 419, Security 6542; final snapshot Sysmon 505, Security 6648. Never copy those checkpoints onto a different fresh Windows log stream.

For a fresh matching batch, initialize its mirror from actual collected records if needed:

```powershell
$events = @(Get-Content C:\EdrSim\Logs	elemetry.jsonl -Encoding UTF8 | ForEach-Object { $_ | ConvertFrom-Json })
$state = [ordered]@{schema_version='1.0'; hostname=$env:COMPUTERNAME; updated_at=(Get-Date).ToUniversalTime().ToString('o'); channels=[ordered]@{}}
foreach ($g in ($events | Group-Object channel)) {
    $state.channels[$g.Name] = @{last_record_id=[long](($g.Group.record_id | Measure-Object -Maximum).Maximum)}
}
$state | ConvertTo-Json -Depth 6 | Set-Content C:\EdrSim\State\collector-state.json -Encoding UTF8
& 'C:\EdrSim\Scripts	elemetry_incremental.ps1'
```

The incremental collector is a batch script, not a live stream, and file creation under EdrSim can generate self-telemetry. It can report new records even if no manual test is performed. No complete log-reset handling or retention-loss recovery was demonstrated. Do not rewrite timestamps or silently invent missing fields.

## 05.7: controlled benign experiments

Run only harmless actions in the isolated guest. Use a new experiment ID on every run, record start/end UTC, actual target and PID, expected event IDs and observed record IDs. The following is a reproducible example of the action classes, not the exact historical record stream.

```powershell
$testStart = Get-Date
$id = [guid]::NewGuid().ToString()
$p = Start-Process notepad.exe -PassThru
$p.Id
Start-Sleep -Seconds 2
Stop-Process -Id $p.Id
$dir = "C:\EdrSim\Tests\Experiment-$id"
New-Item -ItemType Directory -Path $dir | Out-Null
Set-Content -Path "$dir\TC-03.txt" -Value 'Project25 benign test'
$key = "HKCU:\Software\EdrSim\Experiment-$id"
New-Item -Path $key -Force | Out-Null
New-ItemProperty -Path $key -Name TestValue -Value OriginalValue -PropertyType String | Out-Null
Set-ItemProperty -Path $key -Name TestValue -Value Project25-Modified
Rename-Item -Path $key -NewName "Experiment-$id-Renamed"
curl.exe --max-time 10 http://10.10.250.5:8080/lab-test
Resolve-DnsName "p25-$id.invalid" -ErrorAction SilentlyContinue
```

Start the Kali policy service before the HTTP test. No external DNS configuration is needed; the isolated DNS test may time out. `HKCU` refers to the executing user's hive. The registry path is deliberately restricted to the lab test area. Do not remove other registry entries.

Inspect actual events:

```powershell
Get-WinEvent -FilterHashtable @{LogName='Microsoft-Windows-Sysmon/Operational'; StartTime=$testStart; Id=1,3,5,11,12,13,14,22} | Select-Object TimeCreated,Id,RecordId,Message
Get-WinEvent -FilterHashtable @{LogName='Security'; StartTime=$testStart; Id=4688,4689,5156} | Select-Object TimeCreated,Id,RecordId,Message
& 'C:\EdrSim\Scripts	elemetry_incremental.ps1'
```

Use a new export filename rather than overwriting the original `telemetry-experiment-v1.jsonl`. Record expected versus observed results in a new ground-truth CSV/JSON. Original ground truth is a reference, not automatically applicable to a different VM.

| Historical test | Expected | Recorded status |
|---|---|---|
| TC-01 process start | Sysmon 1 / Security 4688 | PASS |
| TC-02 process exit | Sysmon 5 / Security 4689 | PASS |
| TC-03 file creation | Sysmon 11 | PASS |
| TC-04 registry key creation | Sysmon 12 | PASS |
| TC-05 registry value set | Sysmon 13 | PASS |
| TC-06 registry rename | Sysmon 14 | PARTIAL; alternative 12/13/12 events |
| TC-07 local HTTP | Sysmon 3 | PARTIAL; missing process attribution |
| TC-08 DNS query | Sysmon 22 | PASS; timeout permitted |

## 05.8–05.10: validate and transfer

Transfer a frozen export via a temporary share to Kali, verify SHA256 before and after, then remove the mapping. Keep the original dataset in `datasets/windows/` privately. The original Phase 05 transfer package contained 23 project files plus SHA256SUMS.txt; all checks passed. Original ZIP was `Project25-Phase05.zip` (75,656 bytes). Do not recreate its historical hash by guessing.

Kali, after original private snapshot restoration:

```bash
cd ~/Project25
source .venv/bin/activate
python tests/validate_windows_dataset.py
sha256sum datasets/windows/telemetry-experiment-v1.jsonl
```

Fixed expected result: 342 records, 19 required fields, 0 errors, 0 duplicates; SHA256 `2a1bdf0099a2bdb280d139548e26312c04169804ecacbb7ed92f0c38bb333648`. This validator is intentionally tied to the historical dataset; use the generic Phase 06 loader for freshly generated datasets.

## Historical findings

- RF-01: registry rename represented by CreateKey/SetValue/DeleteKey rather than a recorded Event 14 in that test. This does not prove bypass.
- RF-02: 7/9 network events had complete image/GUID/user attribution, 2/9 incomplete. Root cause unknown.
- RF-03: 186 Sysmon records compared; mean absolute timestamp difference 2.0883 s; maximum 52.3735 s; 17 exceed 5 s. Not detection latency. Preserve Event Log timestamp, Sysmon payload UTC and collector timestamp separately.
- Ground truth: 6 full passes, 2 partial, 0 complete failures (75% full acceptance of benign telemetry tests). Not threat detection accuracy.

See existing `docs/phase05/README.md` and `docs/phase05/research-findings.md` for original implementation details. Private validation CSV/JSON reports and ground truth are listed in 06.
