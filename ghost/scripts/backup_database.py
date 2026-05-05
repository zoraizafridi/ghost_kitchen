"""
Logical backup via mysqldump. Requires `mysqldump` on PATH.
Uses DB_* from .env in the project root (same convention as apply_migrations.py).
"""
from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    load_dotenv(root / ".env", override=True)
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = os.getenv("DB_PORT", "3306")
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASS", "")
    db_name = os.getenv("DB_NAME", "ghost_kitchen")

    out_dir = root / "backups"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_file = out_dir / f"{db_name}_{stamp}.sql"

    cmd = [
        "mysqldump",
        f"-h{host}",
        f"-P{port}",
        f"-u{user}",
        "--single-transaction",
        "--routines",
        "--triggers",
        db_name,
    ]
    env = os.environ.copy()
    if password:
        # Avoid exposing DB password in process args.
        env["MYSQL_PWD"] = password
    print("Writing:", out_file)
    with open(out_file, "wb") as f:
        subprocess.run(cmd, stdout=f, check=True, env=env)
    print("Done.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except FileNotFoundError:
        print("mysqldump not found. Install MySQL client tools and ensure they are on PATH.", file=sys.stderr)
        raise SystemExit(1)
    except subprocess.CalledProcessError as e:
        print(e, file=sys.stderr)
        raise SystemExit(e.returncode)
