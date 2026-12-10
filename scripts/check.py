#!/usr/bin/env python3
"""Verification toolbox; synthetic CI settings, never the caller's database."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "budo_database"
FRONTEND = APP / "frontend"
TEST_DATA = tempfile.TemporaryDirectory(prefix="budobase-check-data-")


def run(command, *, cwd=ROOT, env=None):
    print("+", " ".join(map(str, command)), flush=True)
    subprocess.run(command, cwd=cwd, env=env, check=True)


def test_environment():
    env = os.environ.copy()
    # Never inherit a development/production target, including through dotenv.
    env.update(
        DATABASE_URL="sqlite:///:memory:",
        DJANGO_ENVIRONMENT="development",
        DJANGO_SETTINGS_MODULE="budo_database.settings.development",
        REDIS_URL="",
        BUDOBASE_DATA_DIR=TEST_DATA.name,
        PYTHONDONTWRITEBYTECODE="1",
    )
    return env


def changed_files():
    if "BUDOBASE_CHANGED_FILES" in os.environ:
        return os.environ["BUDOBASE_CHANGED_FILES"].splitlines()
    result = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=ACMR", "origin/main"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return sorted(set(result.stdout.splitlines() + untracked.stdout.splitlines()))


def fast():
    run([sys.executable, "-I", "scripts/check_refs.py"])
    run(
        [
            sys.executable,
            "-I",
            "scripts/check_refs.py",
            "budo_database/AGENTS.md",
            "budo_database/docs",
        ]
    )
    run(["git", "diff", "--check"])
    changed = [p for p in changed_files() if (ROOT / p).is_file()]
    python = [p for p in changed if p.endswith(".py") and p != "scripts/check_refs.py"]
    if python:
        run([sys.executable, "-m", "ruff", "check", *python])
        run([sys.executable, "-m", "ruff", "format", "--check", *python])
    env = test_environment()
    run([sys.executable, "manage.py", "check"], cwd=APP, env=env)
    backend = [
        p for p in changed if p.startswith("budo_database/") and p.endswith(".py")
    ]
    contract_paths = (
        "budo_database/budo_app/contract_tests/",
        "budo_database/budo_app/management/commands/seed_dev_accounts.py",
        "budo_database/budo_database/settings/development",
    )
    if backend or any(p.startswith("scripts/") for p in changed):
        targets = (
            [
                "budo_app.contract_tests",
                "budo_app.test_react_frontend.ReactShellTests.test_deploy_collects_static_and_generated_directory_is_ignored",
            ]
            if all(p.startswith(contract_paths) for p in backend)
            else []
        )
        run(
            [sys.executable, "manage.py", "test", *targets, "--verbosity", "1"],
            cwd=APP,
            env=env,
        )
    frontend_changed = any(
        p.startswith("budo_database/frontend/") and not p.endswith(".md")
        for p in changed
    )
    if "budo_database/docs/design-system.md" in changed and not frontend_changed:
        run(
            [
                "npm",
                "test",
                "--",
                "src/design-system-contrast.test.js",
                "--maxWorkers=2",
            ],
            cwd=FRONTEND,
            env=env,
        )
    if frontend_changed:
        run(["npm", "test", "--", "--maxWorkers=2"], cwd=FRONTEND, env=env)
        run(["npm", "run", "build"], cwd=FRONTEND, env=env)
        run(["git", "diff", "--exit-code", "--", "budo_app/static/frontend"], cwd=APP)


def postgres():
    env = test_environment()
    external = os.environ.get("BUDOBASE_TEST_DATABASE_URL")
    containers = []
    try:
        if external:
            if not os.environ.get("BUDOBASE_TEST_REDIS_URL"):
                raise RuntimeError(
                    "BUDOBASE_TEST_REDIS_URL must accompany the disposable test database"
                )
            env.update(
                DATABASE_URL=external, REDIS_URL=os.environ["BUDOBASE_TEST_REDIS_URL"]
            )
        else:
            for image, port, extra in [
                (
                    "postgres:16",
                    "5432",
                    [
                        "-e",
                        "POSTGRES_USER=budobase",
                        "-e",
                        "POSTGRES_PASSWORD=budobase",
                        "-e",
                        "POSTGRES_DB=budobase_test",
                    ],
                ),
                ("redis:7-alpine", "6379", []),
            ]:
                name = "budobase-contract-" + uuid.uuid4().hex[:12]
                run(
                    [
                        "docker",
                        "run",
                        "--detach",
                        "--rm",
                        "--name",
                        name,
                        "-p",
                        f"127.0.0.1::{port}",
                        *extra,
                        image,
                    ]
                )
                containers.append(name)
                allocated = (
                    subprocess.check_output(["docker", "port", name, port], text=True)
                    .strip()
                    .rsplit(":", 1)[1]
                )
                key = "DATABASE_URL" if port == "5432" else "REDIS_URL"
                env[key] = (
                    f"postgresql://budobase:budobase@127.0.0.1:{allocated}/budobase_test"
                    if port == "5432"
                    else f"redis://127.0.0.1:{allocated}/0"
                )
            for name, probe in [
                (
                    containers[0],
                    ["pg_isready", "-U", "budobase", "-d", "budobase_test"],
                ),
                (containers[1], ["redis-cli", "ping"]),
            ]:
                for _ in range(60):
                    if (
                        subprocess.run(
                            ["docker", "exec", name, *probe],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                        ).returncode
                        == 0
                    ):
                        break
                    time.sleep(1)
                else:
                    raise RuntimeError("Disposable test service did not become ready")
        run(
            [sys.executable, "manage.py", "test", "--keepdb", "--verbosity", "2"],
            cwd=APP,
            env=env,
        )
    finally:
        for name in containers:
            subprocess.run(["docker", "rm", "--force", name], check=False)


def full(part):
    env = test_environment()
    parts = (
        ["fast", "backend", "postgres", "integrity", "frontend", "production"]
        if part == "all"
        else [part]
    )
    for selected in parts:
        if selected == "fast":
            fast()
        elif selected == "backend":
            run([sys.executable, "-Wd", "manage.py", "test"], cwd=APP, env=env)
        elif selected == "postgres":
            postgres()
        elif selected == "integrity":
            run([sys.executable, "-m", "pip", "check"])
            for args in [["check"], ["makemigrations", "--check", "--dry-run"]]:
                run([sys.executable, "manage.py", *args], cwd=APP, env=env)
        elif selected == "frontend":
            run(["npm", "test", "--", "--maxWorkers=2"], cwd=FRONTEND, env=env)
            run(["npm", "run", "build"], cwd=FRONTEND, env=env)
            run(
                ["git", "diff", "--exit-code", "--", "budo_app/static/frontend"],
                cwd=APP,
            )
        elif selected == "production":
            env.update(
                DJANGO_SETTINGS_MODULE="budo_database.settings",
                DJANGO_ENVIRONMENT="production",
                DJANGO_SECRET_KEY="ci-only-not-a-production-secret-0123456789abcdefghijklmnopqrstuvwxyz",
                APP_URL="example.test",
                REDIS_URL="redis://127.0.0.1:6379/0",
                S3_BUCKET_NAME="ci-test-bucket",
                S3_ACCESS_KEY_ID="ci-test-access-key",
                S3_SECRET_ACCESS_KEY="ci-test-secret-key",
                S3_REGION_NAME="auto",
                S3_ENDPOINT_URL="https://storage.railway.app",
                S3_ADDRESSING_STYLE="virtual",
            )
            run([sys.executable, "manage.py", "check", "--deploy"], cwd=APP, env=env)
            run(
                [sys.executable, "manage.py", "collectstatic", "--noinput", "--clear"],
                cwd=APP,
                env=env,
            )
            run(
                [sys.executable, str(ROOT / "scripts/check_private_s3.py")],
                cwd=APP,
                env=env,
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=["fast", "full"])
    parser.add_argument(
        "--part",
        choices=[
            "all",
            "fast",
            "backend",
            "postgres",
            "integrity",
            "frontend",
            "production",
        ],
        default="all",
    )
    args = parser.parse_args()
    logs = ROOT / ".logs"
    logs.mkdir(exist_ok=True)
    log = logs / f"check-{args.check}-{args.part}-{time.time_ns()}.log"
    started = time.monotonic()
    # Preserve stdout for the concise result while subprocesses inherit the log.
    terminal = os.dup(1)
    status = 0
    with log.open("w") as output:
        sys.stdout.flush()
        sys.stderr.flush()
        os.dup2(output.fileno(), 1)
        os.dup2(output.fileno(), 2)
        try:
            fast() if args.check == "fast" else full(args.part)
        except Exception as error:
            print(f"FAIL: {error}", flush=True)
            status = 1
        finally:
            sys.stdout.flush()
            sys.stderr.flush()
            os.dup2(terminal, 1)
            os.dup2(terminal, 2)
            os.close(terminal)
    print(
        f"check:{args.check} {args.part} {'FAIL' if status else 'PASS'} ({time.monotonic() - started:.1f}s) log={log.relative_to(ROOT)}"
    )
    if status and os.environ.get("CI"):
        print("\n".join(log.read_text().splitlines()[-100:]))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
