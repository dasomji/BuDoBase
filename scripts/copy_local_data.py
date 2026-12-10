#!/usr/bin/env python3
"""Copy legacy development data outside its checkout, retaining every original."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import sqlite3


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-checkout", type=Path, required=True)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Copy after conflict checks; never delete sources",
    )
    args = parser.parse_args()
    checkout = args.source_checkout.expanduser().resolve()
    source = checkout / "budo_database"
    if not (source / "manage.py").is_file():
        raise SystemExit("Source must be a BuDoBase checkout")
    identity = hashlib.sha256(str(checkout).encode()).hexdigest()[:12]
    destination = (
        Path(
            os.environ.get(
                "BUDOBASE_DATA_DIR",
                str(
                    Path(
                        os.environ.get(
                            "XDG_DATA_HOME", Path.home() / ".local" / "share"
                        )
                    )
                    / "budobase"
                    / identity
                ),
            )
        )
        .expanduser()
        .resolve()
    )
    if destination.is_relative_to(checkout):
        raise SystemExit("Destination must be outside the source checkout")
    files = []
    for folder in ["media", "private-media"]:
        for path in sorted((source / folder).rglob("*")):
            if path.is_symlink():
                raise SystemExit(
                    "Symlink in product storage requires an ownership decision"
                )
            if path.is_file():
                relative = path.relative_to(source)
                target = destination / relative
                if target.is_symlink() or any(
                    parent.is_symlink() for parent in target.parents
                ):
                    raise SystemExit(
                        "Symlink in destination requires an ownership decision"
                    )
                if target.exists() and digest(path) != digest(target):
                    raise SystemExit(
                        "Destination conflict; no source is overwritten or removed"
                    )
                files.append((path, target))
    database = source / "db.sqlite3"
    if database.is_symlink() or (destination / "db.sqlite3").is_symlink():
        raise SystemExit("Database symlink requires an ownership decision")
    if database.exists() and (destination / "db.sqlite3").exists():
        raise SystemExit(
            "An existing destination database requires manual reconciliation"
        )
    if args.apply:
        destination.mkdir(parents=True, exist_ok=True)
        os.chmod(destination, 0o700)
        for path, target in files:
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                shutil.copy2(path, target)
            if digest(path) != digest(target):
                raise SystemExit("Copy hash verification failed; original retained")
        if database.exists():
            # SQLite backup captures a consistent database even with a WAL.
            with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as original:
                with sqlite3.connect(destination / "db.sqlite3") as copied:
                    original.backup(copied)
                    if copied.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                        raise SystemExit(
                            "Copied database integrity check failed; original retained"
                        )
    print(
        f"copy_local_data {'PASS' if args.apply else 'DRY-RUN'} files={len(files)} sqlite={int(database.exists())} originals=retained destination={destination}"
    )


if __name__ == "__main__":
    main()
