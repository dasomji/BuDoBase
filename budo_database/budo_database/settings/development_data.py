"""Persistent local storage, separate for each checkout unless explicitly selected."""

import hashlib
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

CHECKOUT = Path(__file__).resolve().parents[3]
CHECKOUT_ID = hashlib.sha256(str(CHECKOUT).encode()).hexdigest()[:12]
DATA_ROOT = (
    Path(
        os.environ.get(
            "BUDOBASE_DATA_DIR",
            str(
                Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
                / "budobase"
                / CHECKOUT_ID
            ),
        )
    )
    .expanduser()
    .resolve()
)
if DATA_ROOT.is_relative_to(CHECKOUT):
    raise ImproperlyConfigured("BUDOBASE_DATA_DIR must be outside the checkout")
