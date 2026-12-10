# BuDoBase

BuDoBase helps summer-camp teams manage child records, camp sessions (Turnusse), group allocation, check-in/out, first-aid documentation, pocket money, location planning and Excel intake/export.

For local installation, isolated development databases, synthetic logins and frontend refresh, use the [development guide](docs/agents/development.md). Run the [verification toolbox](docs/agents/verify.md) before handoff. Domain vocabulary lives in the [glossary](GLOSSARY.md); architecture choices and non-goals live in [ADRs](docs/adr/) and [out-of-scope notes](docs/out-of-scope/).

The supported runtime/build configuration is defined by [Python requirements](budo_database/requirements/base.txt), [runtime selection](budo_database/runtime.txt), [frontend scripts](budo_database/frontend/package.json) and [CI](.github/workflows/ci.yml). Keep the generated frontend bundle committed: the CI asset comparison checks it. See the [frontend development contract](budo_database/docs/design-system.md).

Ticket work uses Plane BUDOBASE. Daniel creates tickets; agents work directly in the thread unless requested otherwise. Historical GitHub issue links remain as provenance.

Deployment settings are discovered live with the kitchen production skills. Do not copy production data into a checkout, seed production with development passwords, run a data-repair command against an unapproved target, or infer live configuration from an old guide. The [operational runbooks](docs/agents/operations.md) retain audit-security, restore, storage and image-repair requirements.

## Repairing legacy HTML entities

The maintained repair command is [fix_html_entities](budo_database/budo_app/management/commands/fix_html_entities.py). Inspect its dry-run result on an explicitly selected approved database before authorizing a write. From the application directory, use the following command through the selected environment:

```text
python manage.py fix_html_entities --dry-run
```

A non-dry run changes stored text; scope it with --turnus-id where appropriate and retain a verified backup. No repair is performed by the contract migration.
