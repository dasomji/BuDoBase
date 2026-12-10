# Operational safety and recovery

Use the installed find-production skill to discover the current deployment; do not infer it from repository notes. Read platform settings live and use the secrets/deployment skills before changing them.

## Audit boundary and recovery

The maintained [audit security runbook](../../budo_database/docs/operations/audit-security-readiness.md) and machine-readable manifest are intentionally retained. The human production gate remains blocked; do not infer approval from unit tests. Validate using `budo_database/budo_app/management/commands/check_audit_security_readiness.py#Command`. After an approved restore, reconcile every Turnus in the external deletion register before ordinary access; protect backups/exports and retain no child payload in logs (`budo_database/budo_app/audit_readiness.py#validate_manifest`, `budo_database/budo_app/models.py#AuditEvent`). No manifest approval or production release is authorized by this migration.

## Destructive historical migration

The [Happy Cleaning migration runbook](../../budo_database/docs/operations/happy-cleaning-todo-contract-migration.md) retains the recovery constraint: take and verify a restorable database backup before applying the retired-table migration; reversal cannot reconstruct normalized rows (`budo_database/budo_app/migrations/0081_remove_happy_cleaning_todo.py`).

## Location-image recovery

Keep the [JPEG orientation procedure](../../budo_database/docs/operations/location-image-orientation.md). Dry-run first; legacy upload provenance must be established before --assume-normalized. A commit timestamp does not prove deployment/normalization. Do not race repairs with uploads. Acknowledgement ambiguity or cleanup failure can leave both keys; retain referenced objects and reconcile reported leftovers (`budo_database/budo_app/management/commands/repair_auslagerorte_image_orientation.py#Command`).

## Google Maps and key restrictions

Use separate browser and server keys. The browser bootstrap and map loader expose only the browser setting (`budo_database/budo_app/read_contracts/bootstrap.py#bootstrap`, `budo_database/frontend/src/components/google-map.jsx`). Server reverse-geocoding/routes use `budo_database/budo_app/google_maps_gateway.py#reverse_geocode` and `budo_database/budo_app/google_maps_gateway.py#route_duration_minutes`.

Operational requirements, not verified platform facts: restrict browser API capability and exact website origins; restrict server API capability and egress where possible; review unrelated enabled APIs, old grants, quotas and billing alerts. Browser-visible keys need API restrictions even when referrer restrictions exist. Never log signed storage URLs or server keys. Limitation: live key restrictions, historical grants/revocations and expiry were not inspected by this migration. Recheck provider guidance before making changes.

## Storage preservation

Use the [storage cutover guide](storage.md) before changing any backend or authoritative byte source.

Development data copies must verify counts/hashes and retain originals; no deletion is authorized. Production's configured object stores and private authorization remain the source (`budo_database/budo_database/settings/production.py#STORAGES`, `budo_database/budo_app/private_storage.py#PrivateFirstAidS3Storage`). A filesystem copy is not a production storage migration. Before any storage cutover, establish authoritative bytes, copy/verify them and retain the original until the owner confirms deletion.
