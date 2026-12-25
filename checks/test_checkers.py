# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests of the checking tools themselves. They live outside tests/, because that folder is frozen with the results.

    python -m unittest discover -s checks        # standard library only
"""
from __future__ import annotations

import datetime
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import law_check  # noqa: E402
import meaning  # noqa: E402
import recheck  # noqa: E402
import robustness  # noqa: E402


class Formulas(unittest.TestCase):
    """Known answers from textbooks and tables, so that a wrong formula cannot agree with itself."""

    def test_t_point(self):
        self.assertAlmostEqual(recheck.t_point(24, 0.025), 2.063899, places=5)
        self.assertAlmostEqual(recheck.t_point(10, 0.025), 2.228139, places=5)

    def test_wilson(self):
        low, high = recheck.wilson(8, 10, recheck.Z)
        self.assertAlmostEqual(low, 0.4901625, places=5)
        self.assertAlmostEqual(high, 0.9433178, places=5)

    def test_kappa(self):                               # 20 yes-yes, 5 yes-no, 10 no-yes, 15 no-no
        a = ["y"] * 25 + ["n"] * 25
        b = ["y"] * 20 + ["n"] * 5 + ["y"] * 10 + ["n"] * 15
        self.assertAlmostEqual(recheck.kappa(a, b), 0.4)

    def test_verdict(self):
        self.assertEqual(recheck.verdict(0.7, 0.8, 0.7, True), "pass")
        self.assertEqual(recheck.verdict(0.6, 0.8, 0.7, True), "needs_review")
        self.assertEqual(recheck.verdict(0.2, 0.3, 0.1, False), "fail")

    def test_sign_test_and_holm(self):
        self.assertAlmostEqual(robustness.sign_test(9, 1), 22 / 1024)
        self.assertEqual(robustness.sign_test(0, 0), 1.0)
        self.assertEqual(robustness.holm({"a": 0.01, "b": 0.04, "c": 0.03}), {"a": 0.03, "c": 0.06, "b": 0.06})


class Guards(unittest.TestCase):
    def test_unchanged_project_is_clean(self):
        self.assertEqual(recheck.run().problems, [])

    def test_a_missing_file_is_a_problem(self):
        self.assertTrue(recheck.run(recheck.Files(changed={recheck.AUDIT: b"{}"})).problems)

    def test_a_changed_verdict_is_named(self):
        data = recheck.Files().json(recheck.AUDIT)
        data["results"][0]["status"] = "fail"
        d = recheck.Files(changed={recheck.AUDIT: json.dumps(data).encode()})
        self.assertTrue(any("data:DQ-01: verdict" in p for p in recheck.run(d, skip=("fingerprints",)).problems))

    def test_no_study_code_is_imported(self):
        for name in ("recheck", "meaning", "robustness", "law_check"):
            for line in (ROOT / "tools" / f"{name}.py").read_text(encoding="utf-8").splitlines():
                if line.startswith(("import ", "from ")):
                    self.assertIn(line.split()[1].split(".")[0], sys.stdlib_module_names | {"recheck", "meaning"}, line)


class Meaning(unittest.TestCase):
    LAW = ["The provider shall, where appropriate, inform the authority within 15 days."]
    QUOTE = "shall, where appropriate, inform the authority"

    def kinds(self, text: str) -> set[str]:
        return {w.split(":")[0] for w in meaning.warnings(text, self.QUOTE, self.LAW)}

    def test_faithful_wording(self):
        self.assertEqual(self.kinds("Where appropriate, the provider must inform the authority within 15 days."), set())

    def test_changed_wording(self):
        self.assertIn("strength", self.kinds("Where appropriate, the provider may inform the authority."))
        self.assertIn("actor", self.kinds("Where appropriate, the deployer shall inform the authority."))
        self.assertIn("condition", self.kinds("The provider shall inform the authority."))
        self.assertIn("number", self.kinds("Where appropriate, the provider shall inform the authority within 3 days."))
        self.assertIn("scope", self.kinds("Where appropriate, the provider shall always inform the authority."))
        self.assertIn("negation", self.kinds("Where appropriate, the provider shall not inform the authority."))


class Law(unittest.TestCase):
    def test_dates(self):
        law = recheck.Files().json(law_check.CHANGES)
        self.assertIn("as it stood", law_check.on(datetime.date(2025, 1, 1), law)[0])
        self.assertIn("STALE", law_check.on(datetime.date(2026, 7, 27), law)[0])
        self.assertIn("UNKNOWN", law_check.on(datetime.date(2027, 1, 1), law)[-1])

    def test_a_forgotten_duty_stops_the_check(self):
        law = recheck.Files().json(law_check.CHANGES)
        law["changes"][0]["requirements"] = []
        with self.assertRaises(SystemExit):
            law_check.touched(recheck.Files(changed={law_check.CHANGES: json.dumps(law).encode()}))


class Pdfs(unittest.TestCase):
    def test_every_pdf_is_as_new_as_its_page(self):
        made = json.loads((ROOT / "docs" / "pdf" / "sources.json").read_text(encoding="utf-8"))
        self.assertEqual({Path(p).name for p in made}, {p.name for p in (ROOT / "docs" / "pdf").glob("*.pdf")})
        for pdf, record in made.items():
            for name, digest in {pdf: record["pdf"], **record["sources"]}.items():
                self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest,
                                 f"{name}: run python tools/make_docs_pdfs.py")


if __name__ == "__main__":
    unittest.main()
