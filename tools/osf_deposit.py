# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Put the results on OSF: build the deposit folder, make a private draft, and submit it only when the author says so.

    python tools/osf_deposit.py build  FOLDER --label 2026-12-25     # collect the files (needs kp26kit)
    python tools/osf_deposit.py draft  FOLDER [--resume DRAFT]        # private draft: text, licence, subjects, files
    python tools/osf_deposit.py check  FOLDER --draft DRAFT           # compare the draft with the folder again
    python tools/osf_deposit.py submit FOLDER --draft DRAFT --author-said-yes
    python tools/osf_deposit.py doi    REGISTRATION

`draft` makes nothing public. `submit` cannot be undone: a registration can only be withdrawn. OSF then sends the author
an e-mail with an approval link and approves by itself after 48 hours. The token is read from OSF_TOKEN; it is never
printed or written to a file. Every upload is compared with the local file by SHA-256. Standard library only, except
for `build`. Based on the OSF tools of the author's EARLY-ACT KP26 repository.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "osf" / "OSF_REGISTRATION.md"
API = "https://api.osf.io/v2"
FILES = "https://files.osf.io/v1/resources"
SCHEMA = "6afb9b928dd335a001daa56c"                       # Open-Ended Registration
SUMMARY, KNOWN = "432-2", "432-4"                         # its two questions: summary; what was known before
KNOWN_ANSWER = "Analyses in this plan have been conducted already"
LIST = "DEPOSIT_SHA256SUMS.txt"
WAIT = 2.0                                                # seconds before the first retry


# ------------------------------------------------------------------------------------------------ text and files
def text() -> dict[str, str]:
    """The parts of osf/OSF_REGISTRATION.md by heading, checked against OSF's rules and the freeze."""
    parts = dict(re.findall(r"^## (.+?)\n\n(.*?)(?=\n## |\Z)", TEXT.read_text(encoding="utf-8"), re.S | re.M))
    parts = {k: v.strip() for k, v in parts.items()}
    if missing := {"Title", "Description", "Tags", "Subjects", "Summary"} - set(parts):
        raise SystemExit(f"{TEXT.name}: missing {sorted(missing)}")
    if len(parts["Description"]) > 1000:
        raise SystemExit(f"the description has {len(parts['Description'])} characters; OSF takes 1000")
    if any(c in parts["Summary"] + parts["Description"] for c in "<>&"):
        raise SystemExit("the text must not hold the characters < > &, because OSF changes them")
    if json.loads((ROOT / "freeze" / "FREEZE.json").read_text(encoding="utf-8"))["merkle_root"] not in parts["Summary"]:
        raise SystemExit("the summary does not hold the Merkle root of freeze/FREEZE.json")
    return parts


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files_in(folder: Path) -> dict[str, str]:
    """name -> SHA-256 of every file, after a check against the list made by `build`."""
    listed = dict(reversed(line.split("  ", 1)) for line in (folder / LIST).read_text(encoding="utf-8").splitlines())
    found = {p.name: sha256(p) for p in sorted(folder.iterdir()) if p.is_file()}
    if any(p.is_dir() for p in folder.iterdir()):
        raise SystemExit("the deposit folder must hold files only")
    if {n: h for n, h in found.items() if n != LIST} != listed:
        raise SystemExit(f"the folder does not match {LIST}: build it again")
    return found


def build(folder: Path, label: str) -> None:
    sys.path.insert(0, str(ROOT / "tools"))
    from package import build as package
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty")
    text()
    package(folder, label)
    copies = {p.name: p for p in sorted((ROOT / "docs" / "pdf").glob("*.pdf"))}
    copies |= {"Audit_Report.pdf": ROOT / "reports" / "audit_report.pdf", "FREEZE.json": ROOT / "freeze" / "FREEZE.json",
               "SHA256SUMS.txt": ROOT / "SHA256SUMS.txt", "NOTICE.md": ROOT / "NOTICE.md", "CITATION.cff": ROOT / "CITATION.cff"}
    for name, source in copies.items():
        shutil.copyfile(source, folder / name)
    lines = [f"{sha256(p)}  {p.name}" for p in sorted(folder.iterdir())]
    (folder / LIST).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(lines) + 1} files in {folder}")


# ------------------------------------------------------------------------------------------------ talking to OSF
def call(method: str, url: str, body: dict | bytes | None = None) -> dict:
    token = os.environ.get("OSF_TOKEN") or sys.exit("OSF_TOKEN is not set in this environment")
    raw = isinstance(body, bytes)
    data = body if raw or body is None else json.dumps(body).encode()
    kind = "application/octet-stream" if raw else "application/vnd.api+json"
    for attempt in range(4):
        request = urllib.request.Request(url, data=data, method=method,
                                         headers={"Authorization": f"Bearer {token}", "Content-Type": kind})
        try:
            with urllib.request.urlopen(request, timeout=600) as r:
                answer = r.read()
                return json.loads(answer) if answer else {}
        except urllib.error.HTTPError as e:
            # Reading or storing twice is harmless. Making a draft or a registration twice is not, so POST never repeats.
            if method in ("GET", "PUT") and (e.code >= 500 or e.code == 429) and attempt < 3:
                time.sleep(WAIT * 2 ** attempt)
                continue
            raise SystemExit(f"OSF refused {method} {url.split('?')[0]} ({e.code}): {e.read().decode('utf-8', 'ignore')[:400]}")
        except urllib.error.URLError as e:
            if method in ("GET", "PUT") and attempt < 3:
                time.sleep(WAIT * 2 ** attempt)
                continue
            raise SystemExit(f"OSF cannot be reached: {e.reason}")
    raise AssertionError


def pages(url: str) -> list[dict]:
    out = []
    while url:
        page = call("GET", url)
        out += page["data"]
        url = (page.get("links") or {}).get("next")
    return out


def uploaded(node: str) -> dict[str, dict]:
    """name -> {sha256, path} of every file in the draft."""
    items = pages(f"{API}/draft_nodes/{node}/files/osfstorage/?page%5Bsize%5D=100")
    return {i["attributes"]["name"]: {"path": i["attributes"]["path"],
                                      "sha256": ((i["attributes"].get("extra") or {}).get("hashes") or {}).get("sha256")}
            for i in items}


def subject_ids(names: list[str]) -> list[str]:
    """The ids of the subjects and of everything above them, because OSF stores the whole branch."""
    ids: list[str] = []
    for name in names:
        hits = [s for s in pages(f"{API}/subjects/?filter%5Btext%5D={urllib.parse.quote(name)}&page%5Bsize%5D=100")
                if s["attributes"]["text"].strip().lower() == name.lower()]
        if not hits:
            print(f"note: OSF has no subject called {name!r}; left out")
            continue
        subject: dict | None = hits[0]
        while subject:
            ids.append(subject["id"])
            parent = ((subject.get("relationships") or {}).get("parent") or {}).get("data")
            subject = call("GET", f"{API}/subjects/{parent['id']}/")["data"] if parent else None
    if not ids:
        raise SystemExit("OSF needs at least one subject and none was found")
    return list(dict.fromkeys(ids))


def by_name(url: str, name: str, field: str) -> str:
    for item in pages(url):
        if (item["attributes"].get(field) or "").strip().lower() == name.lower():
            return item["id"]
    raise SystemExit(f"OSF has no {name!r} at {url.split('?')[0]}")


def known_answer() -> str:
    for block in pages(f"{API}/schemas/registrations/{SCHEMA}/schema_blocks/?page%5Bsize%5D=100"):
        words = block["attributes"].get("display_text") or ""
        if block["attributes"].get("block_type") == "select-input-option" and words.startswith(KNOWN_ANSWER):
            return words
    raise SystemExit(f"the OSF form has no answer that starts with {KNOWN_ANSWER!r}")


def same_title(title: str) -> dict[str, list[str]]:
    """Registrations and drafts of the author that already have this title."""
    return {kind: [r["id"] for r in pages(f"{API}/users/me/{kind}/?page%5Bsize%5D=100")
                   if r["attributes"].get("title") == title and not r["attributes"].get("withdrawn")]
            for kind in ("registrations", "draft_registrations")}


# ------------------------------------------------------------------------------------------------ the steps
def draft(folder: Path, resume: str | None) -> str:
    local, words = files_in(folder), text()
    old = same_title(words["Title"])
    if old["registrations"]:
        raise SystemExit(f"already registered: https://osf.io/{old['registrations'][0]}/ ; nothing was done")
    if old["draft_registrations"] and not resume:
        raise SystemExit(f"a draft with this title exists: add --resume {old['draft_registrations'][0]}")
    if resume:
        d = call("GET", f"{API}/draft_registrations/{resume}/")["data"]
    else:
        d = call("POST", f"{API}/draft_registrations/", {"data": {"type": "draft_registrations", "relationships": {
            "registration_schema": {"data": {"type": "registration-schemas", "id": SCHEMA}}}}})["data"]
    did, node = d["id"], d["relationships"]["branched_from"]["data"]["id"]
    print(f"draft {did}, files in {node}")
    licence = by_name(f"{API}/licenses/?page%5Bsize%5D=100", "Other", "name")
    call("PATCH", f"{API}/draft_registrations/{did}/", {"data": {
        "id": did, "type": "draft_registrations",
        "attributes": {"title": words["Title"], "description": words["Description"], "category": "data",
                       "tags": [t.strip() for t in words["Tags"].split(";")],
                       "node_license": {"year": "2026", "copyright_holders": ["KEYUR SHAILESHKUMAR PATEL"]},
                       "registration_responses": {SUMMARY: words["Summary"], KNOWN: known_answer()}},
        "relationships": {"license": {"data": {"type": "licenses", "id": licence}}}}})
    ids = subject_ids([s.strip() for s in words["Subjects"].split(";")])
    call("PUT", f"{API}/draft_registrations/{did}/relationships/subjects/",
         {"data": [{"type": "subjects", "id": i} for i in ids]})
    there = uploaded(node)
    for name, digest in local.items():
        if name in there and there[name]["sha256"] == digest:
            print(f"kept     {name}")
            continue
        where = there[name]["path"] + "?kind=file" if name in there else f"/?kind=file&name={urllib.parse.quote(name)}"
        call("PUT", f"{FILES}/{node}/providers/osfstorage{where}", (folder / name).read_bytes())
        print(f"uploaded {name}")
    check(folder, did)
    print(f"Private draft to read: https://osf.io/registries/drafts/{did}/review")
    return did


def check(folder: Path, did: str) -> None:
    """Stop unless the draft holds the same words, the same files and nothing else."""
    local, words = files_in(folder), text()
    d = call("GET", f"{API}/draft_registrations/{did}/")["data"]
    a, problems = d["attributes"], []
    for field, want in [("title", words["Title"]), ("description", words["Description"])]:
        if a.get(field) != want:
            problems.append(f"the {field} is different")
    stored = a.get("registration_responses") or {}
    if stored.get(SUMMARY) != words["Summary"]:
        problems.append("the summary is different")
    if not str(stored.get(KNOWN)).startswith(KNOWN_ANSWER):
        problems.append("the form does not say that the analyses are already done")
    there = {n: f["sha256"] for n, f in uploaded(d["relationships"]["branched_from"]["data"]["id"]).items()}
    problems += [f"{n}: {'missing' if n not in there else 'other bytes'} on OSF" for n, h in local.items() if there.get(n) != h]
    problems += [f"{n}: on OSF but not in the folder" for n in there if n not in local]
    if not call("GET", f"{API}/draft_registrations/{did}/subjects/")["data"]:
        problems.append("no subject is stored")
    if problems:
        raise SystemExit("NOT READY\n  " + "\n  ".join(problems))
    print(f"CHECKED: {len(local)} files with the same SHA-256, and the text word for word")


def submit(folder: Path, did: str, said_yes: bool) -> str:
    if not said_yes:
        raise SystemExit("Not submitted. A registration cannot be undone: ask the author first, then add --author-said-yes")
    check(folder, did)
    if old := same_title(text()["Title"])["registrations"]:
        raise SystemExit(f"already registered: https://osf.io/{old[0]}/ ; nothing was submitted")
    r = call("POST", f"{API}/registrations/", {"data": {"type": "registrations", "attributes": {
        "draft_registration": did, "registration_choice": "immediate"}}})["data"]
    print(f"SUBMITTED: https://osf.io/{r['id']}/ . The author approves it with the link in OSF's e-mail; "
          "otherwise it approves itself after 48 hours")
    return r["id"]


def doi(registration: str) -> str | None:
    found = [i["attributes"]["value"] for i in pages(f"{API}/registrations/{registration}/identifiers/")
             if i["attributes"].get("category") == "doi"]
    print(f"https://doi.org/{found[0]}" if found else "no DOI yet: it comes after the approval")
    return found[0] if found else None


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    s = p.add_subparsers(dest="step", required=True)
    for step in ("build", "draft", "check", "submit"):
        q = s.add_parser(step)
        q.add_argument("folder", type=Path)
        if step == "build":
            q.add_argument("--label", required=True)
        if step == "draft":
            q.add_argument("--resume", metavar="DRAFT")
        if step in ("check", "submit"):
            q.add_argument("--draft", required=True)
        if step == "submit":
            q.add_argument("--author-said-yes", action="store_true")
    s.add_parser("doi").add_argument("registration")
    a = p.parse_args()
    if a.step == "build":
        build(a.folder, a.label)
    elif a.step == "draft":
        draft(a.folder, a.resume)
    elif a.step == "check":
        check(a.folder, a.draft)
    elif a.step == "submit":
        submit(a.folder, a.draft, a.author_said_yes)
    else:
        doi(a.registration)


if __name__ == "__main__":
    main()
