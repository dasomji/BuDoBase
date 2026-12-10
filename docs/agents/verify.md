# Verification toolbox

Commands run from the repository root; install [development dependencies](development.md) first. `scripts/check.py#main` prints one result and writes full output under ignored .logs; CI prints failure tails and uploads the logs (`.github/workflows/ci.yml`). Output estimates below describe typical runs, not performance guarantees.

| Check | Command | Coverage | Approximate runtime / output | Recommended when |
| --- | --- | --- | --- | --- |
| check:fast | `./scripts/check fast` | Root and application doc references, diff whitespace, changed Python syntax lint and formatting, Django checks, contract tests for changed backend code, doc-enforced preview/contrast tests; full frontend tests/build when frontend source/config changes | seconds–minutes / one line, detailed log | Every commit |
| check:full | `./scripts/check full` | Every existing Ubuntu CI gate: warnings-enabled SQLite tests; disposable PostgreSQL/Redis suite; dependency compatibility/system/migration checks; frontend suite/build/committed-asset diff; production deploy/static/private-S3 assertions | several minutes / one line, detailed log | Review and handoff |
| Backend | `./scripts/check full --part backend` | Complete Django suite with warnings | minutes / one line, test log | Backend/auth/data changes |
| PostgreSQL/Redis | `./scripts/check full --part postgres` | Complete integration suite against disposable services | minutes / one line, test log | Transactions, locking, realtime |
| Integrity | `./scripts/check full --part integrity` | Dependency compatibility, Django checks, migration drift | seconds / one line | Models/dependencies/settings |
| Frontend | `./scripts/check full --part frontend` | Vitest, Vite build, committed asset diff | minutes / one line | UI/CSS changes |
| Production settings | `./scripts/check full --part production` | Synthetic deploy checks, collectstatic, S3 signing invariants | seconds / one line | Storage/deployment configuration |
| Host acceptance | `lizardtail doctor` then the [development workflow](development.md) | Isolated DB startup, migrations and exposed login/page readiness | host-dependent / interactive output | Runtime/preview changes |

Implementation: `scripts/check.py#fast`, `scripts/check.py#full`, `scripts/check.py#postgres` and `scripts/check_private_s3.py`. Frontend checks bound Vitest worker concurrency to two without changing test cases or timeouts; this avoids oversubscribing shared hosts (`scripts/check.py#full`). CI runs the same full-check parts on Ubuntu PRs/main, retaining the existing job identities and additional explicit integrity/build/storage checks (`.github/workflows/ci.yml`). All test uploads use an external temporary directory, overriding any inherited BUDOBASE_DATA_DIR (`scripts/check.py#test_environment`). PostgreSQL mode creates its own disposable containers and removes them in a finally block. CI may supply BUDOBASE_TEST_DATABASE_URL and BUDOBASE_TEST_REDIS_URL for its disposable service pair; never point these at a real database.

## Hook and partial staging

`./scripts/install-hooks` installs the tracked hook through core.hooksPath and refuses to replace an unknown configured hook directory. `.githooks/pre-commit` chains an executable legacy Git hook. `scripts/pre_commit.py#main` exports the index into a temporary tree, reuses installed dependencies, checks exactly that snapshot and retains logs outside it. A failure prevents committing without stashing or overwriting unstaged changes.

## Known coverage limits

- No app-wide static typecheck exists for this Python/JavaScript app. Changed Python receives incremental Ruff parse/invalid-construct checks and formatting (`ruff.toml`); types and broad unused-import cleanup require a separate baseline. Changed frontend receives the real compiler/build and rendered-DOM suite rather than claiming TypeScript coverage.
- No repository-wide browser journey or physical-device runner is declared. For changed UI/runtime behavior, manually verify login, membership/selection, the changed page and failure recovery, first-aid/private media, relevant realtime flows, and print preview with synthetic data. Unit tests do not establish browser chrome, CSS cascade, printing or websocket delivery. This migration adds no UI behavior.
- Production data, live S3 access, Google billing/key restrictions and email delivery are outside PR CI. Synthetic URL assertions do not establish live service availability (`scripts/check_private_s3.py`).
- Historical screenshots/PDFs and checkpoint notes remain on preservation hold until every artifact is reviewed and uploaded with textual results. They are dated evidence, not current QA; new output belongs in ignored .evidence and the external evidence service. The old capture tooling remains with that held archive.
- Phase app setup/import/sync and default-branch deployment verification are incomplete. Follow-up must inventory values by key name, retain originals, and obey platform-reference ownership. This prevents a v5 stamp.
- Audit production-security readiness remains blocked until its human gate is satisfied; local tests never approve it ([operations](operations.md)).

## Mutation and acceptance proof

Changes to seeded-account safety and local storage require contract tests (`budo_database/budo_app/contract_tests/test_development.py`). The PR records the tested mutations and results. Historical evidence retention is not a protected product-behavior change. Cross-family review and final acceptance belong to the parent migration thread; this child never merges.
