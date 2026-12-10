# Storage changes and safe cutover

Change storage through its abstraction rather than constructing local paths from a field name. A remote object supports open/read/size/url but need not have a filesystem path. The workbook import and export seams are `budo_database/budo_app/excelProcessor.py` and `budo_database/budo_app/excel_views.py`; inspect their current storage calls before changing a backend. Generated response exports are temporary response data, not durable uploaded media.

## Upload and lifecycle requirements

Validate the complete image batch before writing any object. Database transactions cannot roll back S3 writes; a failed batch must reconcile newly created objects. The source defines configurable file/count/decoded-pixel limits (`budo_database/budo_database/settings/base.py#LOCATION_IMAGE_MAX_FILES`, `budo_database/budo_app/forms.py`, `budo_database/budo_app/location_services.py`). Do not copy limits into a guide.

Location metadata retention was deliberately selected in the historical storage decision; first-aid processing has its own privacy boundary and must not inherit that choice (`budo_database/budo_app/models.py#AuslagerorteImage`, `budo_database/budo_app/models.py#AttachmentImage`). Presigned URLs are bearer access: never log full signed URLs and expect expired views to need a refresh. Private first-aid media must continue through its authorization-checking application endpoint (`budo_database/budo_app/private_storage.py#PrivateFirstAidS3Storage`).

Deletion/replacement must coordinate row and byte lifecycle. Reconcile referenced keys before considering orphan deletion; an old workbook can be unreferenced yet retained intentionally. Never bulk-delete every unreferenced object without a retention decision (`budo_database/budo_app/models.py#delete_replaced_file`, `budo_database/budo_app/models.py#delete_uploaded_file`).

## Cutover checklist

1. Inventory nonempty field names and all candidate source files; classify referenced, missing and orphaned keys without copying personal payloads into reports.
2. Establish the authoritative bytes. If the running deployment filesystem holds the last copy, preserve it before a redeploy can replace that container.
3. Prepare isolated destination storage and test storage-neutral code with synthetic uploads/workbooks. Keep static assets on their existing independent backend (`budo_database/budo_database/settings/production.py#STORAGES`).
4. Copy referenced bytes while preserving exact keys. Skip only after content/size verification; capture counts and hashes and retain originals.
5. Verify every referenced key, decode representative images, import representative approved workbooks and check authenticated delivery, URL expiration, content type and replacement/deletion behavior.
6. Cut over only after approval and verification; smoke-test upload/display/import with synthetic data and keep secrets/signed URLs out of logs.
7. Reconcile again before applying a separate retention/deletion policy. No data deletion follows automatically from a successful copy.

Limitation: provider region immutability, endpoint/addressing style, CORS, billing and maximum URL lifetimes were researched at a historical date, not reverified here. Read the actual destination credentials/settings and current provider guidance before changing them. Do not infer the live source dataset from a local checkout. Browser-direct upload would bypass synchronous processing and needs its own finalize/validation/CORS design; it is not part of this migration.
