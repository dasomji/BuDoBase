# Working on read contracts

Do not recreate a whole-application graph for each page. Keep shell/bootstrap data separate from route-owned data, and constrain sensitive fields and Turnus access at the server boundary. Use `budo_database/budo_app/read_contracts/` and `budo_database/budo_app/read_contract_tests/` as the executable specifications. Measure query counts, response bytes and serialization changes with synthetic data; old route/payload inventories are not current budgets.

A successful write must invalidate the route resources it affects without exposing unrelated private fields. Before changing cache behavior, inspect `budo_database/budo_app/models.py#invalidate_profile_cache` and the owning read-contract tests. Realtime transport does not replace server-authoritative concurrency/version validation; inspect `budo_database/budo_app/kid_edit_commands.py#execute_kid_edit` and `budo_database/budo_app/happy_cleaning_commands.py`.

Register new page routes with trailing slashes. Preserve historical POST aliases through `budo_database/budo_app/urls.py#legacy_slashless_page`; a redirect is not a safe replacement for a POST target.
