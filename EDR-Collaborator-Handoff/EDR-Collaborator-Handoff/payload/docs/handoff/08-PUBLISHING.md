# 08 — Publish and collaborate without opening the isolated lab

## Owner: publish actual source

The original Kali intentionally has no external default route. Keep this property. Use Git on the physical host to publish. Do not attach NAT to a vulnerable/isolated lab just to upload code.

### 1. Review and commit on Kali

Install this documentation bundle, then inspect the actual project:

```bash
cd ~/Project25
source .venv/bin/activate
git status --short
git log --oneline -5
git ls-files
```

Ensure `.gitignore` excludes `.venv/`, `__pycache__/`, `*.pyc`, `logs/`, `datasets/`, `evidence/`, `*.db`, `*.pcap`, `*.pcapng`, `.env`, `imports/`, private Phase 05 reports and audit/sensor snapshots. Add ignores for private Phase 06 reports, VM images, editor recovery and private archives if not already present. Review tracked files too: `.gitignore` does not remove files already tracked or historical secrets.

Stage only reviewed files. If present and not yet committed, stage Phase 06.2 files explicitly:

```bash
git add edr/__init__.py edr/core/__init__.py edr/rules/__init__.py edr/correlation/__init__.py edr/storage/__init__.py edr/evaluation/__init__.py edr/core/event_loader.py tests/test_event_loader.py
```

If Phase 06.3/06.4 exist, inspect and test them before adding their explicit paths. Stage only the installed handoff docs and scripts (plus reviewed `.gitignore` changes):

```bash
git add README.md CONTRIBUTING.md docs/handoff scripts/handoff .gitignore
git diff --cached --name-only
git diff --cached --stat
git diff --cached
```

Review complete history before publishing; deleted secrets remain in Git history. If any credential or private file is found, stop, rotate affected credentials and remediate history with the repository owner before sharing.

```bash
git log main --format= --name-only | sort -u
python -m unittest discover -s tests -p 'test_*.py' -v
git commit -m "Complete verified EDR baseline and collaborator documentation"
git status --short
git rev-parse HEAD
```

If nothing new is staged, no extra commit is necessary. Do not use `git add .` blindly. Do not stage raw artifacts. Save the exact approved commit SHA.

### 2. Create a Git bundle on Kali

```bash
mkdir -p ~/EDR-Transfer
git bundle create ~/EDR-Transfer/EDR-main.bundle main
git bundle verify ~/EDR-Transfer/EDR-main.bundle
cd ~/EDR-Transfer
sha256sum EDR-main.bundle > EDR-main.bundle.sha256
```

A Git bundle contains the committed branch and its reachable history, not untracked data. Transfer bundle and checksum to the physical host via a temporary share or another approved offline method. Remove the mapping afterward. Do not transfer raw datasets in the same public repository workflow.

### 3. Host Windows PowerShell (not the guest)

Install Git for Windows from the official source if absent: https://git-scm.com/download/win. Verify `git --version`. Use an empty staging directory. Example transfer folder: `D:\EDR-Transfer`.

```powershell
Set-Location D:\EDR-Transfer
Get-FileHash .\EDR-main.bundle -Algorithm SHA256
Get-Content .\EDR-main.bundle.sha256
git clone -b main .\EDR-main.bundle EDR-Publish
Set-Location EDR-Publish
git remote set-url origin https://github.com/khaliedsaiedamer2004-cmyk/EDR.git
git remote -v
git ls-remote --heads origin
```

Compare hashes before clone. Authenticate with your own GitHub account using Git Credential Manager/browser or another authorized GitHub authentication method. Never paste tokens into repository files, commands containing the remote URL, or chat. If the repository is empty (successful ls-remote, no branch output), then:

```powershell
git push -u origin main
git rev-parse HEAD
git ls-remote origin refs/heads/main
```

Compare the local SHA to remote SHA. If the remote already contains commits, fetch and inspect before pushing; do not force-push or discard a remote README. For an independently initialized repository, owner review and an explicit merge may be necessary. If authentication fails, repository state is unknown, not empty. Verify on GitHub web UI that the expected commit, files and README appear. Set repo Private and invite authorized teammates via Settings > Collaborators/Manage access (UI labels may vary).

## Ongoing offline collaboration

Each member maintains an internet-enabled host clone and an isolated guest clone. Host fetches and reviews updates, creates a bundle of the approved branch, and transfers it into the guest. Guest imports it (example for main):

```bash
git fetch /path/to/EDR-main.bundle main:refs/remotes/host/main
git switch main
git merge --ff-only host/main
```

Develop on a unique branch inside the guest. Commit reviewed changes. Export that branch to a new bundle (replace `feature/my-task` with the actual branch):

```bash
git bundle create ~/EDR-Transfer/my-task.bundle feature/my-task
```

On the host clone, fetch the guest bundle into a new local branch, inspect, then push only that branch:

```bash
git fetch /path/to/my-task.bundle feature/my-task:refs/heads/feature/my-task
git push -u origin feature/my-task
```

Use a unique branch or inspect existing branch before updating. Open pull requests on GitHub. Do not force-update an existing branch; coordinate merges. Keep the experimental dataset in separate private storage with hashes. Offline development can proceed without the policy service or Windows VM when using the frozen dataset.
