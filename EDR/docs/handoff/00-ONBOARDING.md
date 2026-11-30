# 00 — New collaborator onboarding (Phase 00)

## Choose your reproduction mode

**Mode A — same source and frozen experimental results (recommended):** clone the approved Git commit, create the Python environment, restore the privately shared data archive and validate its SHA256. This is sufficient for offline Phase 06 development and does not require starting Windows.

**Mode B — rebuild the two-VM lab:** follow 01–05. You will reproduce the architecture and procedures, not the exact original runtime event stream. Use your own new dataset and record differences.

**Mode C — replicate the original VM disk state:** use a privately authorized powered-off VM copy or export, subject to Windows licensing, credential review and hypervisor constraints. See 06. Do not publish VM images on GitHub.

## Prerequisites

- Physical host: original host Windows 10, 16 GB RAM, D: SSD used for VM storage. Other hosts can work but are not automatically identical.
- Oracle VirtualBox; observed original host version 7.1.2 and Kali Guest Additions 7.1.12. Confirm exact versions on the owner host before claiming a matched environment.
- Kali Linux VM, Windows 10 VM, legitimate installation media. Original exact ISO hashes and VM CPU/RAM settings were not recorded in the available transcript. Owner must capture them.
- Python 3.13.7, SQLite 3.46.1 observed on Kali; PowerShell 5.1.19041.3803 and Sysmon 15.22, schema 4.91 observed on Windows.
- Git, shell, basic Python/PowerShell skills. Git 2.50.1, pip 25.2, curl 8.15, Nmap 7.95, tcpdump 4.99.5 and Wireshark 4.4.7 were observed on original Kali. Nmap/tcpdump/Wireshark are not required by the verified loader.
- Repository access, sufficient private disk storage, and a designated dataset custodian.

## Get the code

On the physical host or other authorized internet-enabled machine:

```bash
git clone https://github.com/khaliedsaiedamer2004-cmyk/EDR.git Project25
git -C Project25 rev-parse HEAD
```

Use the SHA supplied by the owner for exact baseline source. If the Kali VM is offline, the host can create a Git bundle (`git -C Project25 bundle create EDR-main.bundle main`), transfer it through a temporary VirtualBox share, then run in Kali:

```bash
git clone -b main /path/to/EDR-main.bundle ~/Project25
cd ~/Project25
python3 -m venv .venv
source .venv/bin/activate
python -m unittest discover -s tests -p 'test_*.py' -v
```

Do not overwrite an existing project directory. If already present, use `git status` and coordinate an update. Remove shared-folder mappings after copying. Read 06 for the frozen dataset and 08 for bidirectional host/guest Git collaboration.

## Acceptance

Record the exact Git SHA, Python version, SQLite version, test count, dataset SHA256, VM configuration and any deviations. A Git clone alone is not a VM clone.
