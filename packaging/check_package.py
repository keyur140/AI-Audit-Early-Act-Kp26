"""Check the built package before it can be uploaded.

    python packaging/extract.py && python -m build packaging
    python packaging/check_package.py files       # looks into the wheel and the source archive
    python -m pip install packaging/dist/*.whl    # in a clean environment
    python packaging/check_package.py commands    # starts every command, runs an audit and its report
    python packaging/check_package.py modules     # loads every module (needs the extra "all")

0.1.0 and 0.1.1 were uploaded with commands that did not start and without the
licence text, because nothing looked. Each check here stops the upload.
Uses the standard library only. Not legal advice.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import zipfile
from pathlib import Path

from extract import fixed_files

PACKAGING = Path(__file__).resolve().parent
REPO = PACKAGING.parent
PARTS = {"evaluation/__init__.py", "evaluation/timings.py"}
PACKAGES = ("audit_runner", "regulation_mapper", "reporting")

# Runs audit_runner and reporting to their last line on 240 made-up applicants, so that no download is needed.
# One model is prepared as in the study, one as many people do it (0.1.2 stopped there, ISSUES #32), and
# the third is one that SHAP cannot explain (the charts of 0.1.2 stopped at a third model, ISSUES #33).
# The columns are the ones the package reads from the real data set (OpenML credit-g).
FULL_RUN = """
import runpy, sys, joblib, numpy as np, pandas as pd, sklearn.datasets
from pathlib import Path
from types import SimpleNamespace
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import BaggingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

rng, n = np.random.default_rng(26), 240
status = ["male single", "female div/dep/mar", "male mar/wid", "male div/sep"]
X = pd.DataFrame({
    "age": rng.integers(19, 70, n), "credit_amount": rng.integers(250, 9000, n),
    "duration": rng.integers(4, 60, n), "personal_status": pd.Categorical(rng.choice(status, n)),
})
y = pd.Series(np.where(X["duration"] + rng.normal(0, 12, n) < 40, "good", "bad"), dtype="category", name="class")
sklearn.datasets.fetch_openml = lambda *args, **kwargs: SimpleNamespace(data=X.copy(), target=y.copy())
steps = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), ["personal_status"]),
                           ("num", StandardScaler(), ["age", "credit_amount", "duration"])])
model = Pipeline([("pre", steps), ("clf", LogisticRegression(max_iter=1000))]).fit(X, y)
Path("results/models").mkdir(parents=True)
joblib.dump(model, "results/models/logistic_regression.joblib")
steps = ColumnTransformer([
    ("num", make_pipeline(SimpleImputer(), StandardScaler()), ["duration", "credit_amount", "age"]),
    ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(drop="first")), ["personal_status"])])
model = Pipeline([("pre", steps), ("clf", RandomForestClassifier(20, random_state=0))]).fit(X, y)
joblib.dump(model, "results/models/random_forest.joblib")
model = Pipeline([("pre", steps), ("clf", BaggingClassifier(n_estimators=5, random_state=0))]).fit(X, y)
joblib.dump(model, "results/models/bagging.joblib")
runpy.run_module("audit_runner", run_name="__main__")
sys.argv = ["reporting", "--no-uk"]
runpy.run_module("reporting", run_name="__main__")
"""


def check_files() -> list[str]:
    version = tomllib.loads((PACKAGING / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    stem = f"ai_audit_act_kp26-{version}"
    dist = sorted(p.name for p in (PACKAGING / "dist").glob("*") if p.suffix in (".whl", ".gz"))
    expected = [f"{stem}-py3-none-any.whl", f"{stem}.tar.gz"]
    if dist != expected:
        return [f"packaging/dist holds {dist}, expected {expected}"]

    problems = []
    licence = (REPO / "LICENSE").read_bytes()
    with zipfile.ZipFile(PACKAGING / "dist" / expected[0]) as wheel:
        code = {n: wheel.read(n) for n in wheel.namelist() if not n.startswith(f"{stem}.dist-info/")}
        if licence not in [wheel.read(n) for n in wheel.namelist() if n.endswith("/licenses/LICENSE")]:
            problems.append("the wheel does not hold the licence text")
    with tarfile.open(PACKAGING / "dist" / expected[1]) as sdist:
        names = {m.name.removeprefix(f"{stem}/"): m for m in sdist.getmembers() if m.isfile()}
        if "LICENSE" not in names or sdist.extractfile(names["LICENSE"]).read() != licence:
            problems.append("the source archive does not hold the licence text")
        packed = {n.removeprefix("src/"): sdist.extractfile(m).read() for n, m in names.items() if n.startswith("src/")}

    wanted = {p.relative_to(REPO / "src").as_posix(): p.read_bytes()
              for name in PACKAGES for p in (REPO / "src" / name).rglob("*.py")}
    wanted |= {name: (REPO / "src" / name).read_bytes() for name in PARTS}
    for name, corrected in fixed_files().items():
        if corrected.read_bytes() == wanted.get(name):
            problems.append(f"packaging/fixed/{name} is the same as the file in src/: remove it")
        wanted[name] = corrected.read_bytes()
    for label, found in (("wheel", code), ("source archive", packed)):
        problems += [f"the {label} lacks {n}" for n in sorted(wanted.keys() - found.keys())]
        problems += [f"the {label} holds {n}, which is not part of the package" for n in sorted(found.keys() - wanted.keys())]
        problems += [f"{n} in the {label} is not the file in src/ or packaging/fixed/" for n in sorted(wanted.keys() & found.keys())
                     if wanted[n] != found[n]]

    page = (PACKAGING / "README.md").read_text(encoding="utf-8")
    links = re.findall(r"\]\(([^)\s]+)\)", page) + re.findall(r'(?:href|src)="([^"]+)"', page)
    problems += [f"packaging/README.md links to {link}: a relative link does not work on PyPI"
                 for link in links if not link.startswith(("https://", "#"))]
    return problems


def check_commands() -> list[str]:
    """Start each command as a new user would: from an empty folder, with the installed package only."""
    runs = (
        ("python -m regulation_mapper --help", ["-m", "regulation_mapper", "--help"], 0, "usage: regulation_mapper"),
        ("python -m reporting --help", ["-m", "reporting", "--help"], 0, "usage: reporting"),
        ("python -m audit_runner, without models", ["-m", "audit_runner"], 1, "No models found in results/models/"),
        ("audit_runner, then reporting --no-uk, on made-up data", ["-c", FULL_RUN], 0, "Verification passed"),
        ("the explanations, on many ways to prepare the data", [str(PACKAGING / "check_explanations.py")], 0,
         "explanations: 0 problem(s)"),
    )
    problems = []
    for label, arguments, code, text in runs:
        with tempfile.TemporaryDirectory() as folder:
            done = subprocess.run([sys.executable, *arguments], cwd=folder, capture_output=True, text=True, timeout=900)
            said = done.stdout + done.stderr
            ok = done.returncode == code and text in said and "Traceback" not in said
            if ok and arguments[0] == "-c" and not (Path(folder) / "results" / "timings.json").is_file():
                ok, said = False, "results/timings.json was not written"
        print("ok  " if ok else "FAIL", label)
        if not ok:
            problems.append(f"{label}: exit code {done.returncode}\n{said[-1500:]}")
    return problems


def check_modules() -> list[str]:
    script = (
        "import importlib, pkgutil\n"
        f"for top in {PACKAGES + ('evaluation',)}:\n"
        "    for m in pkgutil.walk_packages(importlib.import_module(top).__path__, top + '.'):\n"
        "        importlib.import_module(m.name); print('ok  ', m.name)\n"
    )
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run([sys.executable, "-c", script], cwd=folder, capture_output=True, text=True, timeout=900)
    print(done.stdout, end="")
    return [done.stderr[-1500:]] if done.returncode else []


def main() -> int:
    checks = {"files": check_files, "commands": check_commands, "modules": check_modules}
    if len(sys.argv) != 2 or sys.argv[1] not in checks:
        print(__doc__, file=sys.stderr)
        return 2
    problems = checks[sys.argv[1]]()
    print(*(f"PROBLEM {p}" for p in problems), sep="\n", end="\n" if problems else "")
    print(f"{sys.argv[1]}: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
