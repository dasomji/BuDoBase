# Trust log

## 2026-12-12 · Merge #214 (Django 6.1.1 → 6.1.4, one pin) under R1

- Case: security sweep PR #214 changes only the Django pin in `budo_database/requirements/base.txt` from 6.1.1 to 6.1.4 (patch release; GHSA-2q44-jvmf-fqjp, GHSA-6v66-qxmf-99r3, GHSA-863v-qwvv-xg3r, GHSA-c7wh-8726-4mmj, GHSA-cc89-hg86-h2hx, GHSA-fh3p-824r-m74q, GHSA-gmp6-3w93-2w6x, GHSA-hp5x-9rj6-742r, GHSA-q4vj-h54x-h77f). No migration (`makemigrations --check` clean), no configuration or environment change. The merge to `main` triggers the Railway production deploy.
- Proposal: audit run 2026-12-12; merge once CI is green on the exact head carrying this entry.
- Decision: rule R1 (dependency PRs, level 3) in the installed register, kitchen release 9d0f05a2ae.
- Scope: this PR only; squash merge after green CI on the head; the Railway deploy it triggers is checked afterwards and an exact revert is covered on failure.
- Rule: R1.
- Link: https://github.com/dasomji/BuDoBase/pull/214

## 2026-12-14 · Merge #215 (weekly dependency update) under R1
- Case: weekly dependency PR #215 changes only pinned versions in `budo_database/requirements/base.txt` and `dev.txt` (asgiref 3.13.0, boto3/botocore 1.44.23, djangorestframework 3.18.3, numpy 2.5.5, pandas 3.1.2, phonenumbers 9.0.45, pillow-heif 1.9.0, Twisted 26.10.0 final, pytz/tzdata 2026.6, sqlparse 0.6.1 and others; graphviz 0.21 for dev) and frontend devDependency versions with the matching `package-lock.json` entries. All patch or minor; no package ships a migration (`makemigrations --check` green), no configuration or environment change. Frontend runtime packages that would change the committed build (tiptap, react, vite, tailwind and others) were held back; CI confirms `budo_app/static/frontend` is unchanged. Cross-family consequence check (Claude Opus): agree. Affects the camp trainers (friends or family). Watch after the Railway deploy: daphne boots cleanly, login and the happy-cleaning websocket work, one image upload and one Excel export succeed.
- Proposal: audit run 2026-12-14; merge once CI is green on the exact head carrying this entry.
- Decision: rule R1 (dependency PRs, level 3) in the installed register, kitchen release 9d0f05a2ae.
- Scope: this PR only; squash merge after green CI on the head; the Railway deploy it triggers is checked afterwards and an exact revert is covered on failure.
- Rule: R1.
- Link: https://github.com/dasomji/BuDoBase/pull/215
