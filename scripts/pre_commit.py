"""Check the exact index without stashing or modifying the working tree."""

import os
from pathlib import Path
import subprocess
import tempfile


def main():
    root = Path(
        subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], text=True
        ).strip()
    )
    changed = subprocess.check_output(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"], text=True
    )
    with tempfile.TemporaryDirectory(prefix="budobase-index-") as temporary:
        snapshot = Path(temporary)
        subprocess.run(
            ["git", "checkout-index", "--all", f"--prefix={snapshot}/"], check=True
        )
        # Git queries must see this repository's history and its staged index.
        env = os.environ.copy()
        env.update(
            GIT_DIR=str(
                subprocess.check_output(
                    ["git", "rev-parse", "--absolute-git-dir"], text=True
                ).strip()
            ),
            GIT_WORK_TREE=str(snapshot),
            BUDOBASE_CHANGED_FILES=changed,
        )
        for relative in [".venv", "budo_database/frontend/node_modules"]:
            target = snapshot / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if (root / relative).exists():
                target.symlink_to(root / relative, target_is_directory=True)
        # Keep logs outside the disposable snapshot.
        (root / ".logs").mkdir(exist_ok=True)
        (snapshot / ".logs").symlink_to(root / ".logs", target_is_directory=True)
        return subprocess.run(
            [str(snapshot / "scripts/check"), "fast"], cwd=snapshot, env=env
        ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
