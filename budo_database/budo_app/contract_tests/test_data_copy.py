"""Exercise the data-copy CLI using synthetic files and an isolated XDG root."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile

from django.test import SimpleTestCase


class LocalDataCopyTests(SimpleTestCase):
    def test_copy_verifies_bytes_retains_sources_and_rejects_conflicts(self):
        script = Path(__file__).resolve().parents[3] / "scripts/copy_local_data.py"
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            checkout = base / "checkout"
            source = checkout / "budo_database/media"
            source.mkdir(parents=True)
            (checkout / "budo_database/manage.py").write_text("# synthetic checkout\n")
            original = source / "synthetic-image.bin"
            original.write_bytes(b"synthetic-private-upload")
            target = base / "persistent"
            env = os.environ.copy()
            env["BUDOBASE_DATA_DIR"] = str(target)
            command = [
                sys.executable,
                str(script),
                "--source-checkout",
                str(checkout),
                "--apply",
            ]
            result = subprocess.run(command, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(original.is_file())
            copied = target / "media/synthetic-image.bin"
            self.assertEqual(copied.read_bytes(), b"synthetic-private-upload")
            self.assertEqual(original.read_bytes(), b"synthetic-private-upload")
            copied.write_bytes(b"different-existing-bytes")
            result = subprocess.run(command, env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(copied.read_bytes(), b"different-existing-bytes")
            self.assertEqual(original.read_bytes(), b"synthetic-private-upload")

    def test_bad_source_cannot_report_success(self):
        script = Path(__file__).resolve().parents[3] / "scripts/copy_local_data.py"
        with tempfile.TemporaryDirectory() as temporary:
            result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--source-checkout",
                    temporary,
                    "--apply",
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0)
