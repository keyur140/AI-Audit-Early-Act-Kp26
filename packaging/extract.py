"""Stage the scoped packages for a PyPI build.

Copies only audit_runner, regulation_mapper and reporting from the
repository src/ tree into packaging/src/, plus the root LICENSE into
packaging/. Generated files are git-ignored and must not be committed:
the repository src/ tree stays the single source of truth, and frozen
files are read, never modified. Not legal advice.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

PACKAGES = ("audit_runner", "regulation_mapper", "reporting")
EXCLUDED = ("app", "evaluation")


def main() -> int:
    packaging = Path(__file__).resolve().parent
    repo = packaging.parent
    source_root = repo / "src"
    staging = packaging / "src"

    missing = [name for name in PACKAGES if not (source_root / name / "__init__.py").is_file()]
    if missing:
        print(f"error: missing scoped package(s): {', '.join(missing)}", file=sys.stderr)
        return 1
    if not (repo / "LICENSE").is_file():
        print("error: root LICENSE not found", file=sys.stderr)
        return 1

    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)

    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store")
    for name in PACKAGES:
        shutil.copytree(source_root / name, staging / name, ignore=ignore)
        print(f"staged {name}")

    for name in EXCLUDED:
        if (staging / name).exists():
            print(f"error: excluded package staged: {name}", file=sys.stderr)
            return 1

    shutil.copyfile(repo / "LICENSE", packaging / "LICENSE")
    print("staged LICENSE")
    print("next: python -m build packaging")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
