# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Do all the pages tell the same story? Titles, identifiers, links, numbering and counts, compared with each other.

    python -m unittest discover -s checks        # standard library only

The numbers on the rendered pages are traced by tools/make_docs.py. These tests cover what a person typed.
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FROZEN = tuple(json.loads((ROOT / "freeze" / "FREEZE.json").read_text(encoding="utf-8"))["files"])
FACTS = json.loads((ROOT / "docs" / "kp26" / "facts.json").read_text(encoding="utf-8"))
REPO = "https://github.com/keyur140/AI-Audit-Early-Act-Kp26"
LISTED = [line.split("  ", 1)[1] for line in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()]
LIVE = {n: (ROOT / n).read_text(encoding="utf-8") for n in LISTED if n not in FROZEN and not n.startswith("tools/templates/")
        and n.endswith((".md", ".yml", ".yaml", ".cff", "zenodo.json", "codemeta.json", "Dockerfile")) and (ROOT / n).exists()}
PAGES = {n: t for n, t in LIVE.items() if n.endswith(".md")}


def ids(page: str, pattern: str) -> list[str]:
    return re.findall(pattern, PAGES[page], re.M)


def anchors(text: str) -> set[str]:
    """The names GitHub gives to the headings of a page."""
    out = set()
    for h in re.findall(r"^#+ (.+)$", text, re.M):
        h = re.sub(r"\[([^\]]*)\]\([^)]*\)|[*`]", lambda m: m[1] or "", h).strip().lower()
        out.add(re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", h)))
    return out


class SameStory(unittest.TestCase):
    def none(self, problems: list[str]):
        self.assertEqual(problems, [], "\n" + "\n".join(problems))

    def test_one_title_and_one_author(self):
        title = re.search(r'^title: "(.+)"$', LIVE["CITATION.cff"], re.M)[1]
        zenodo = json.loads(LIVE[".zenodo.json"])
        self.assertEqual(zenodo["title"], title)
        for name in ("README.md", "AUTHORS.yaml", "wiki/Home.md", "NOTICE.md", "wiki/How-to-cite.md"):
            self.assertIn(title, LIVE[name].replace("*", ""), name)
        self.none([f"{n}: ORCID {o}" for n, t in LIVE.items() for o in re.findall(r"\b\d{4}-\d{4}-\d{4}-\d{3}[\dX]\b", t)
                   if o != "0009-0008-5261-043X"])

    def test_one_repository_one_root_one_commit(self):
        freeze = json.loads((ROOT / "freeze" / "FREEZE.json").read_text(encoding="utf-8"))
        known = {freeze["merkle_root"], "e60fc30c789de9dd4d7d8d520b155958b8eead4f"}
        self.none([f"{n}: {h}" for n, t in PAGES.items() for h in re.findall(r"\b(?:[0-9a-f]{64}|[0-9a-f]{40})\b", t) if h not in known])
        self.none([f"{n}: {u}" for n, t in LIVE.items() for u in re.findall(r"https://github\.com/keyur140/[\w.-]*[Aa]udit[\w-]*", t) if u != REPO])

    def test_every_link_leads_somewhere(self):
        bad = []
        for name, text in PAGES.items():
            text = re.sub(r"```.*?```", "", text, flags=re.S)
            for link in re.findall(r"\]\(([^)\s]+)", text):
                if link.startswith(REPO + "/blob/main/"):
                    path, _, anchor = link.removeprefix(REPO + "/blob/main/").partition("#")
                    target = ROOT / path
                elif link.startswith(("http", "mailto:")):
                    continue
                else:
                    path, _, anchor = link.partition("#")
                    folder = ROOT / "docs" if name.startswith("wiki/") and path.startswith("img/") else (ROOT / name).parent
                    target = folder / path if path else ROOT / name
                if not target.exists():
                    bad.append(f"{name}: {link}")
                elif anchor and target.suffix == ".md" and anchor not in anchors(target.read_text(encoding="utf-8")):
                    bad.append(f"{name}: no heading for {link}")
            for page in re.findall(r"\[\[[^\]|]+\|([^\]]+)\]\]", text):
                if not (ROOT / "wiki" / f"{page}.md").exists():
                    bad.append(f"{name}: no wiki page {page}")
        self.none(bad)

    def test_every_command_names_a_program_that_exists(self):
        self.none([f"{n}: python {p}" for n, t in LIVE.items() for p in re.findall(r"\bpython3? ((?:[\w-]+/)*[\w-]+\.py)\b", t)
                   if not (ROOT / p).exists()])

    def test_logs_are_numbered_and_mentioned_entries_exist(self):
        issues = ids("ISSUES.md", r"^\| (\d+) \|")
        limits, decisions = (ids("docs/research_log.md", rf"^\| {c}(\d+) \|") for c in "LD")
        deviations, later = ids("DEVIATIONS.md", r"^\| K(\d+) \|"), ids("DECISIONS.md", r"^\| K(\d+) \|")
        for entries in (issues, limits, decisions, deviations, later):
            self.assertEqual([int(i) for i in entries], list(range(1, len(entries) + 1)))
        bad = []
        for name, text in PAGES.items():
            bad += [f"{name}: ISSUES #{i}" for i in re.findall(r"ISSUES(?:\.md)?\)? ?#(\d+)", text) if i not in issues]
            bad += [f"{name}: L{i}" for i in re.findall(r"\bL(\d+)\b", text) if i not in limits]
            bad += [f"{name}: D{i}" for i in re.findall(r"\bD(\d+)\b", text) if i not in decisions]
            bad += [f"{name}: the log ends at L{limits[-1]}" for i in re.findall(r"L1 to L(\d+)", text) if i != limits[-1]]
            bad += [f"{name}: the register ends at D{decisions[-1]}" for i in re.findall(r"D1 to D(\d+)", text) if i != decisions[-1]]
        self.none(bad)

    def test_counts_in_sentences(self):
        """The same count has the same value wherever a person typed it."""
        extracted, judged = FACTS["req_extracted"], FACTS["gold_req_judged"]
        said = [(r"\b(\d+) check results", FACTS["audit_checks"]), (r"\b\d+ of (?:the |all )?(\d+) (?:extracted )?(?:requirements|duties)\b",
                {extracted, judged, FACTS["cov_applicable"], FACTS["gold_testability_n"], FACTS["gold_right"], FACTS["uk_mapped"], 26}),
                (r"\b(\d+) duties in changed passages|\b(\d+) of the 120 requirements sit in changed", FACTS["law_touched"]),
                (r"\b([\d,]+) (?:planted )?changes (?:of \d+ kinds|to the saved)", FACTS["atk_tried"]),
                (r"\b(\d+) files \(code|\b(\d+) files are frozen", FACTS["frozen_files"]),
                (r"between (\d+) and \d+ duties", int(FACTS["ext_per_run_min"])), (r"between \d+ and (\d+) duties", int(FACTS["ext_per_run_max"]))]
        bad, seen = [], 0
        for name, text in PAGES.items():
            for pattern, value in said:
                for m in re.finditer(pattern, text.replace("*", "")):
                    number = int(next(g for g in m.groups() if g).replace(",", ""))
                    seen += 1
                    if number not in (value if isinstance(value, set) else {value}):
                        bad.append(f"{name}: '{m[0]}' but the facts say {value}")
        self.none(bad)
        self.assertGreater(seen, 15)

    def test_the_checklist_score_is_the_sum_of_its_rows(self):
        rows = ids("docs/KP26_CHECKLIST.md", r"^\| \d+ \| [^|]+ \| ([^|]+) \|")
        yes, half = sum(r.startswith("yes") for r in rows), sum(r.startswith("half") for r in rows)
        applicable = sum(not r.startswith("not applicable") for r in rows)
        self.assertEqual(len(rows), 20)
        self.assertIn(f"Score: {yes} yes and {half} half out of {applicable} applicable items", PAGES["docs/KP26_CHECKLIST.md"])

    def test_every_main_page_says_which_law_was_read(self):
        for name in ("README.md", "docs/GUIDE.md", "docs/RESULTS.md", "docs/CLAIMS.md", "docs/LAW_VERSION.md", "osf/OSF_REGISTRATION.md",
                     "wiki/Home.md", "wiki/Guided-tour.md", "wiki/Limits-and-issues.md", "CITATION.cff", ".zenodo.json", "codemeta.json"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertRegex(text, r"2024", name)
            if name != "CITATION.cff" and name != "codemeta.json":
                self.assertRegex(text, r"2026|later amendments", name)

    def test_the_old_label_page_is_replaced(self):
        self.assertIn("data/gold/README.md", PAGES["docs/LABELS.md"])
        self.assertIn("docs/LABELS.md", PAGES["README.md"])

    def test_every_published_number_has_a_source_on_the_page(self):
        saved = json.loads((ROOT / "docs" / "kp26" / "published_benchmarks.json").read_text(encoding="utf-8"))
        page = PAGES["docs/BENCHMARKS.md"]
        for s in saved["sources"]:
            doi = re.search(r"doi:(10\.[^\s,]+)", s["where"])
            self.assertIn(f"https://doi.org/{doi[1]}" if doi else s["url"], page, s["id"])
            self.assertIn(s["authors"].split(",")[0], page, s["id"])
            self.assertRegex(s["published"], r"^20\d\d-\d\d")
            for name, value in s["numbers"].items():
                self.assertEqual(FACTS[f"pub_{s['id']}_{name}"], value)

    def test_the_live_page_shows_the_facts(self):
        page = re.sub(r"<(style|script).*?</\1>|<[^>]+>", " ", (ROOT / "docs" / "index.html").read_text(encoding="utf-8"), flags=re.S)
        page, f = re.sub(r"\s+", " ", page), FACTS
        for text in (f"{f['gold_right']}/{f['gold_req_judged']} real duties", f"({f['gold_right'] / f['gold_req_judged']:.1%})",
                     f"{f['gold_testability_right']}/{f['gold_testability_n']} testability", f"{f['manual_right']}/{f['manual_compared']} same verdict",
                     f"kappa {f['manual_kappa']:.2f}", f"{f['uk_align']} · {f['uk_differ']} · {f['uk_none']} EU beside UK, of {f['uk_mapped']} duties",
                     f"{f['cov_with_evidence']} of {f['cov_applicable']} applicable duties have some automated evidence; {f['cov_no_evidence']} have none",
                     f"{f['audit_pass']} checks pass, {f['audit_needs_review']} need review, {f['audit_fail']} fails",
                     f"{f['law_touched']} of {f['gold_req_extracted']} requirements", f"{f['frozen_files']} files frozen"):
            self.assertIn(text, page)

    def test_the_same_dois_everywhere(self):
        zenodo, every_version, first, osf = re.findall(r'^(?:doi|    value): "(.+)"$', LIVE["CITATION.cff"], re.M)
        texts = {**LIVE, "docs/index.html": (ROOT / "docs" / "index.html").read_text(encoding="utf-8")}
        for name, text in texts.items():
            found = set(re.findall(r"10\.17605/OSF\.IO/\w+|10\.5281/zenodo\.\d+", text, re.I))
            self.assertLessEqual(found, {zenodo, every_version, first, osf}, name)
        for name in ("README.md", "wiki/Home.md", "wiki/How-to-cite.md", "codemeta.json", "docs/index.html"):
            self.assertIn(zenodo, texts[name], name)
            self.assertIn(osf, texts[name], name)
        version = re.search(r"^version: (.+)$", LIVE["CITATION.cff"], re.M)[1]
        self.assertEqual({json.loads(LIVE[n])["version"] for n in (".zenodo.json", "codemeta.json")}, {version})
        for name in ("README.md", "wiki/Home.md"):
            self.assertIn(f"Release v{version} on Zenodo:** [{zenodo}]", texts[name], name)


if __name__ == "__main__":
    unittest.main()
