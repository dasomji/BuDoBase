"""Production storage assertions retained from the original CI workflow."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "budo_database"))
import django

django.setup()
from django.core.files.storage import default_storage
from storages.backends.s3 import S3Storage

assert isinstance(default_storage, S3Storage)
assert default_storage.bucket_name == "ci-test-bucket"
assert default_storage.querystring_auth is True
assert default_storage.querystring_expire == 6 * 60 * 60
assert default_storage.file_overwrite is False
url = default_storage.url("auslagerorte_images/ci-example.jpeg")
assert "X-Amz-Expires=21600" in url
assert "X-Amz-Signature=" in url
