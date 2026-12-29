"""Make the star in a folder of a test, as make_db.sh and night.sh make it in the project."""

import shutil
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
PLACE = "work/new.duckdb"                                 # where profiles.yml says that dbt works
DBT = str(Path(sys.executable).with_name("dbt"))


def make_the_star(folder: Path, *words: str) -> subprocess.CompletedProcess:
    """Run dbt in this folder, with the project's own models. The database is folder/work/new.duckdb."""
    for name in ("models", "macros"):
        if not (folder / name).exists():
            shutil.copytree(PROJECT / name, folder / name)
    for name in ("dbt_project.yml", "profiles.yml"):
        shutil.copy(PROJECT / name, folder)
    return subprocess.run([DBT, "--quiet", "--no-use-colors", "build", *words], cwd=folder,
                          capture_output=True, text=True, encoding="utf-8")
