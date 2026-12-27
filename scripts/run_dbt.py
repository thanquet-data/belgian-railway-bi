"""Use the isolated dbt executable and project-local profile without shell activation."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SECRET = "DBT_ENV_SECRET_RAILWAY_PASSWORD"


def main() -> int:
    binary = ROOT / ".venv-dbt" / ("Scripts/dbt.exe" if os.name == "nt" else "bin/dbt")
    env = dict(os.environ, DBT_PROFILES_DIR=str(ROOT / ".dbt-local"),
               DBT_SEND_ANONYMOUS_USAGE_STATS="false")
    if sys.argv[1:] != ["--version"]:
        key, _, value = (ROOT / ".env.dbt").read_text("ascii").strip().partition("=")
        if key != SECRET or not value or "\n" in value:
            raise SystemExit("Check the single credential in .env.dbt")
        env[SECRET] = value
    return subprocess.run([str(binary), *sys.argv[1:]], cwd=ROOT / "dbt", env=env).returncode


if __name__ == "__main__":
    raise SystemExit(main())
