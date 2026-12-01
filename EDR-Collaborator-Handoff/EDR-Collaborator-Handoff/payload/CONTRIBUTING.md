# Contributing to Project 25

## Shared working agreement

The repository owner controls `main`; each member works on a task branch. Use the latest approved commit and record its SHA. Do not commit raw Windows logs, databases, VM disks, credentials, private evidence, or the virtual environment. Keep the lab isolated. No shared GitHub credentials; use individual accounts and approved repository permissions.

## Daily workflow (on an internet-enabled host, or an authorized development machine)

```bash
git clone https://github.com/khaliedsaiedamer2004-cmyk/EDR.git Project25
cd Project25
git switch main
git pull --ff-only origin main
git switch -c feature/short-task-name
```

Inside the isolated lab, use a Git bundle transferred from the host instead of connecting the lab to the internet. See the publishing guide. Do not run `git pull` inside an intentionally offline VM.

Before committing, run applicable tests, inspect `git status --short`, stage only reviewed source files, and inspect `git diff --cached`. Commit with a clear message. Push your own branch and open a pull request. Never force-push `main` or overwrite another member's work.

```bash
git status --short
git add path/to/reviewed-file
git diff --cached --stat
git commit -m "Describe the tested change"
git push -u origin feature/short-task-name
```

## Suggested parallel work (proposed, not assigned)

- Endpoint/collector: maintain Windows auditing, normalization and collection.
- Policy/telemetry integration: maintain the local HTTP policy service and data ingestion.
- Detection: maintain rules, matching, severity and correlation.
- Storage and testing: maintain database migrations, repeatable tests and evaluation.
- Documentation and integration: maintain evidence, reports and reproducible demo.

Each member should contribute technical work and tests. Agree on file ownership before editing the same component. A task is complete only when implementation, tests, evidence, limitations and review are present.

## Pull request checklist

- [ ] Task scope, base commit and changed files documented.
- [ ] No credentials, raw telemetry, personal identifiers or virtual disks staged.
- [ ] Existing regression tests pass; new behavior has positive and negative tests.
- [ ] Results are labeled real, synthetic, expected or verified.
- [ ] No unapproved network changes or claim of real attack detection from benign events.
- [ ] Reviewer can reproduce the result using the documented inputs.

Use issues or a shared task board to avoid duplicate work. Record dataset hash, rule version and commit SHA with every experimental result. Keep frozen datasets immutable; create new versioned files for new runs.
