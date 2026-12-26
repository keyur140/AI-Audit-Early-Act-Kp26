# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Does the live demo show the saved results, and does it keep its promise to send nothing anywhere?

    python -m unittest discover -s checks        # standard library only
"""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import make_demo  # noqa: E402  (needs the path above)

PAGE = (ROOT / "docs" / "demo" / "index.html").read_text(encoding="utf-8")
SCRIPT = (ROOT / "docs" / "demo" / "demo.js").read_text(encoding="utf-8")


class Demo(unittest.TestCase):
    def test_the_data_are_the_saved_results(self):
        self.assertEqual((ROOT / "docs" / "demo" / "data.js").read_text(encoding="utf-8"), make_demo.build())

    def test_the_status_rule_on_both_sides_of_a_limit(self):
        for low, high, up, want in ((0.6, 0.7, True, "pass"), (0.3, 0.4, True, "fail"), (0.4, 0.6, True, "needs_review"), (0.5, 0.6, True, "pass"),
                                    (0.3, 0.4, False, "pass"), (0.6, 0.7, False, "fail"), (0.4, 0.6, False, "needs_review"), (None, None, True, "needs_review")):
            self.assertEqual(make_demo.status(low, high, 0.5, up), want, (low, high, up))

    def test_nothing_is_loaded_from_or_sent_to_another_place(self):
        loaded = re.findall(r"<(?:script|img|iframe|source)[^>]*src=\"([^\"]+)\"|<link[^>]*rel=\"stylesheet\"[^>]*href=\"([^\"]+)\"|@import|url\(", PAGE)
        self.assertEqual([a or b for a, b in loaded], ["data.js", "demo.js"])
        self.assertNotRegex(SCRIPT, r"fetch\(|XMLHttpRequest|sendBeacon|WebSocket|localStorage|sessionStorage|document\.cookie|innerHTML|eval\(|import\(")

    def test_no_result_is_typed_into_the_page(self):
        body = re.sub(r"<(style|script|footer).*?</\1>|<!--.*?-->|<[^>]+>", " ", PAGE, flags=re.S)
        numbers = set(re.findall(r"\d[\d.,/]*\d|\d", body))
        self.assertLessEqual(numbers, {"26", "95", "9", "15", "20", "2024", "2026"}, "a number that is not a name, a date or a rule")


if __name__ == "__main__":
    unittest.main()
