# Application scope

Follow the [root instructions](../AGENTS.md), [development guide](../docs/agents/development.md),
[verification toolbox](../docs/agents/verify.md) and [frontend guide](docs/design-system.md).
Use [the glossary](../GLOSSARY.md) and [root ADRs](../docs/adr/).

Preview gotcha: Django serves compiled assets; refresh must clear collected files (`python manage.py collectstatic --clear --noinput`, from this directory). The [development guide](../docs/agents/development.md) owns the complete workflow; this instruction is enforced by `budo_database/budo_app/test_react_frontend.py#test_deploy_collects_static_and_generated_directory_is_ignored`.
