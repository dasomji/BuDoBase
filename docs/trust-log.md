# Trust log

## 2026-12-12 · Merge #214 (Django 6.1.1 → 6.1.4, one pin) under R1

- Case: security sweep PR #214 changes only the Django pin in `budo_database/requirements/base.txt` from 6.1.1 to 6.1.4 (patch release; GHSA-2q44-jvmf-fqjp, GHSA-6v66-qxmf-99r3, GHSA-863v-qwvv-xg3r, GHSA-c7wh-8726-4mmj, GHSA-cc89-hg86-h2hx, GHSA-fh3p-824r-m74q, GHSA-gmp6-3w93-2w6x, GHSA-hp5x-9rj6-742r, GHSA-q4vj-h54x-h77f). No migration (`makemigrations --check` clean), no configuration or environment change. The merge to `main` triggers the Railway production deploy.
- Proposal: audit run 2026-12-12; merge once CI is green on the exact head carrying this entry.
- Decision: rule R1 (dependency PRs, level 3) in the installed register, kitchen release 9d0f05a2ae.
- Scope: this PR only; squash merge after green CI on the head; the Railway deploy it triggers is checked afterwards and an exact revert is covered on failure.
- Rule: R1.
- Link: https://github.com/dasomji/BuDoBase/pull/214
