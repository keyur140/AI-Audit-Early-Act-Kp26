"""Stage the scoped packages for a PyPI build.

Copies audit_runner, regulation_mapper and reporting from the repository
src/ tree into packaging/src/, plus the two evaluation files their commands
use (PARTS) and the root LICENSE. The copies are git-ignored and must not be
committed: the repository src/ tree stays the single source of truth, and
frozen files are read, never modified. Not legal advice.

src/ made the frozen results, so an error found in it later is not corrected
there. The corrected file goes into packaging/fixed/, under the same path, and
takes the place of the copy (first used in 0.1.3, ISSUES #32).

The script stops when a staged file imports a package of this repository that
is not staged. 0.1.0 and 0.1.1 went out without evaluation/timings.py, so
`python -m audit_runner` and `python -m reporting` stopped at the first line.
"""

from __future__ import annotations

import ast
import shutil
import sys
from pathlib import Path

PACKAGES = ("audit_runner", "regulation_mapper", "reporting")
# Single files from a package that is otherwise left out: evaluation holds the
# research experiments, but the commands write their run time with timings.py.
PARTS = {"evaluation": ("__init__.py", "timings.py")}
FIXED = Path(__file__).resolve().parent / "fixed"


def fixed_files() -> dict[str, Path]:
    """The corrected files, by their path inside src/."""
    return {p.relative_to(FIXED).as_posix(): p for p in sorted(FIXED.rglob("*.py"))}


def imported_modules(path: Path) -> set[str]:
    """Every module that a file names in an absolute import, anywhere in it."""
    names = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module)
    return names


def missing_imports(staging: Path, source_root: Path) -> list[str]:
    """Imports of this repository's own packages that the staged copy cannot satisfy."""
    own = {p.name for p in source_root.iterdir() if p.is_dir()}
    problems = []
    for path in sorted(staging.rglob("*.py")):
        for name in sorted(imported_modules(path)):
            target = staging.joinpath(*name.split("."))
            if name.split(".")[0] in own and not (
                target.with_suffix(".py").is_file() or (target / "__init__.py").is_file()
            ):
                problems.append(f"{path.relative_to(staging).as_posix()} imports {name}")
    return problems


def main() -> int:
    packaging = Path(__file__).resolve().parent
    repo = packaging.parent
    source_root = repo / "src"
    staging = packaging / "src"

    wanted = [f"{name}/__init__.py" for name in PACKAGES]
    wanted += [f"{name}/{file}" for name, files in PARTS.items() for file in files]
    missing = [name for name in wanted if not (source_root / name).is_file()]
    if missing:
        print(f"error: not found in src/: {', '.join(missing)}", file=sys.stderr)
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
    for name, files in PARTS.items():
        (staging / name).mkdir()
        for file in files:
            shutil.copyfile(source_root / name / file, staging / name / file)
            print(f"staged {name}/{file}")

    for name, corrected in fixed_files().items():
        if not (staging / name).is_file():
            print(f"error: packaging/fixed/{name} corrects a file that is not in the package", file=sys.stderr)
            return 1
        shutil.copyfile(corrected, staging / name)
        print(f"staged the corrected {name}")

    problems = missing_imports(staging, source_root)
    if problems:
        print("error: the package would not start:", *problems, sep="\n  ", file=sys.stderr)
        return 1

    shutil.copyfile(repo / "LICENSE", packaging / "LICENSE")
    print("staged LICENSE")
    print("next: python -m build packaging")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
