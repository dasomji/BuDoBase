# Development

Install Python dependencies into a root virtual environment and frontend dependencies with dev tooling included:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r budo_database/requirements/checks.txt
npm --prefix budo_database/frontend ci
./scripts/install-hooks
```

Dependency and build contracts: `budo_database/requirements/checks.txt`, `budo_database/frontend/package.json#scripts`, `budo_database/frontend/vite.config.js`.

## Isolated data

Start the managed preview with the installed Lizardtail skill. `lizardtail.project.json#database` declares import-based initialization; a new host needs an approved development import. Never reset/re-import an initialized main database. Feature data is cloned from main, migrated separately, and never merged back as rows.

```sh
lizardtail doctor
lizardtail plan
lizardtail db migrate
lizardtail up
lizardtail status
lizardtail logs
lizardtail exec -- .venv/bin/python budo_database/manage.py migrate --noinput
```

The database mount setting is intentional: changing the container image major without checking its required data-directory layout risks an empty or unusable database (`lizardtail.project.json#volumePath`). Host-only readiness, rootless Docker, user services, reverse proxy and tailnet routing are verified with the installed Lizardtail tooling, not GitHub CI.

Local fallback SQLite, media and private attachments use external per-checkout storage; select an existing verified data directory with BUDOBASE_DATA_DIR when appropriate. The default derives a stable directory under XDG_DATA_HOME or the user's local share directory; it rejects a directory inside the checkout (`budo_database/budo_database/settings/development_data.py#DATA_ROOT`, `budo_database/budo_database/settings/development.py#DATABASES`). Production storage remains separate (`budo_database/budo_database/settings/production.py#STORAGES`).

Before switching an existing checkout, run `scripts/copy_local_data.py` against its legacy local data. It copies and hashes SQLite/media/private attachments, refuses conflicting destinations, and retains originals. Existing managed databases remain untouched (`scripts/copy_local_data.py#main`). Never use a development seed against production or an unapproved imported database.

## Synthetic logins

After migrations in an explicitly selected isolated development/test DATABASE_URL, run the seed through the managed environment:

```sh
lizardtail exec -- .venv/bin/python budo_database/manage.py seed_dev_accounts
```

The accounts are admin@test.com, user@test.com and leitung@test.com with password `password`. Optionally pass `--turnus-id` for an existing synthetic Turnus. Membership and selection are established together; ordinary users do not become staff/admin. Production/non-debug settings and an unspecified database are refused; conflicting existing accounts abort atomically (`budo_database/budo_app/management/commands/seed_dev_accounts.py#Command`, `budo_database/budo_app/contract_tests/test_development.py#DevAccountsTests`).

## Preview freshness

Use `lizardtail refresh` after React/CSS work. The configured update rebuilds the committed frontend bundle and clears collected static files before restarting (`lizardtail.project.json#update`). Keep Django's autoreloader for interactive development. A successful build alone does not show that the exposed process loaded it: hard-refresh the changed page and inspect its API response/interaction. Do not start a duplicate server or change another worktree's route.

Stop/resume with the installed Lizardtail skill and use settle after the owning thread confirms merge and health. Preserve main rows and unrelated instances. The installed skill owns CLI lifecycle details; limitation: host reboot recovery is not established by repository CI.

## Environment and secret migration limit

Secrets belong in Phase and app processes should run under `phase run` once Daniel creates and links this project's app. Limitation: this migration cannot link a missing Phase app; legacy dotenv loading and the Lizardtail env-file route remain until source values are imported/verified in authorized follow-up work. Do not delete the original value source. See the [verification limits](verify.md#known-coverage-limits).
