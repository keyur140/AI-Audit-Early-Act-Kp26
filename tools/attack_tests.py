# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Attack tests: change the evidence on purpose and see which guard notices.

A check that has never failed proves little. This program makes hundreds of small changes, one at a time, in memory
(no file on disk is touched), and runs three guards on each of them:

    content     tools/recheck.py without the fingerprints: do the saved rows, results, quotes and reports still agree?
    seal        the fingerprints of the frozen files (freeze/FREEZE.json) and their published root
    meaning     tools/meaning.py: does the wording of a duty go further than the law text it cites?

    python tools/attack_tests.py            # run all attacks and write docs/kp26/attacks.json
    python tools/attack_tests.py --check    # exit 1 if the saved results differ from a fresh run (CI runs this)

The attacks were written by the same lab that wrote the guards, after the results were known. They show which kinds of
change are caught, not how the project would do against a stranger's attack.
"""
from __future__ import annotations

import csv
import io
import json
import random
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import meaning
import recheck

OUT = recheck.ROOT / "docs" / "kp26" / "attacks.json"
SEED = 20261225
MOST = 60                       # changes tried per attack; where more are possible, a random sample with the fixed seed
AUDIT, DUTIES = "results/audit_results.json", "results/requirements.json"
UK, FACTS, REPORT = "results/uk_comparison.json", "docs/kp26/facts.json", "reports/audit_report.md"
LAW, GOLD = "regulations/clean/eu_ai_act.jsonl", "data/gold/requirement_gold_sample.csv"
HAND, RISK = "data/gold/manual_audit_sample.csv", "results/evaluation/risk_classifier_runs.csv"
FAULTS, RUNS = "results/evaluation/seeded_faults_model_runs.csv", "results/evaluation/extraction_runs.csv"

original = recheck.Files()


def as_json(value) -> bytes:
    return json.dumps(value, ensure_ascii=False).encode()


def as_csv(rows: list[dict]) -> bytes:
    out = io.StringIO()
    w = csv.DictWriter(out, rows[0].keys(), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


def duty_list(data) -> list[dict]:
    return [q for a in data for q in a["requirements"]]


def swap(value: str, options: list[str]) -> str:
    return options[(options.index(value) + 1) % len(options)]


# Each attack is (how many changes are possible, a function that makes change number i and returns {file: bytes}).
def json_attack(rel: str, find, change):
    n = len(find(original.json(rel)))

    def make(i: int) -> dict[str, bytes]:
        data = original.json(rel)
        change(find(data)[i])
        return {rel: as_json(data)}
    return n, make


def csv_attack(rel: str, change, keep=lambda row: True):
    where = [i for i, row in enumerate(original.csv(rel)) if keep(row)]

    def make(i: int) -> dict[str, bytes]:
        rows = original.csv(rel)
        change(rows[where[i]])
        return {rel: as_csv(rows)}
    return len(where), make


def put(key: str, new):
    def change(x: dict) -> None:
        x[key] = new(x[key])
    return change


STATUS = ["pass", "needs_review", "fail"]


def one_word_less(quote: str) -> str:
    words = quote.split()
    return " ".join(words[:len(words) // 2] + words[len(words) // 2 + 1:])


def wrong_article(q: dict) -> None:
    q["chunk_ids"] = ["eu_ai_act:art_50:par_1"]


def raise_folds(x: dict) -> None:
    x["evidence"]["cv_fold_scores"][0] += 0.1


def law_word() -> tuple:
    """Take one word out of a law passage, inside the part that a duty quotes."""
    duties = duty_list(original.json(DUTIES))

    def make(i: int) -> dict[str, bytes]:
        q = duties[i]
        lines = original.text(LAW).splitlines()
        for n, line in enumerate(lines):
            c = json.loads(line)
            if c["chunk_id"] in q["chunk_ids"] and q["source_quote"] in c["text"]:
                c["text"] = c["text"].replace(q["source_quote"], one_word_less(q["source_quote"]))
                lines[n] = json.dumps(c, ensure_ascii=False)
        return {LAW: "\n".join(lines).encode()}
    return len(duties), make


def report_digit() -> tuple:
    """Change the value in one row of the printed report."""
    rows = [m.span(1) for m in re.finditer(r"^\| \[[^\]]+\] \| [^|]+ \| (-?\d+\.\d+) \|", original.text(REPORT), re.M)]

    def make(i: int) -> dict[str, bytes]:
        text, (a, b) = original.text(REPORT), rows[i]
        return {REPORT: (text[:a] + f"{float(text[a:b]) + 0.1:.3f}" + text[b:]).encode()}
    return len(rows), make


def report_status() -> tuple:
    rows = [m.span(1) for m in re.finditer(r"^\| \[[^\]]+\] \|(?: [^|]+ \|){4} (\w+) \|$", original.text(REPORT), re.M)]

    def make(i: int) -> dict[str, bytes]:
        text, (a, b) = original.text(REPORT), rows[i]
        return {REPORT: (text[:a] + swap(text[a:b], STATUS) + text[b:]).encode()}
    return len(rows), make


def fact_value() -> tuple:
    # facts about the attacks themselves are left out: they are made from the result of this program
    names = sorted(k for k, v in original.json(FACTS).items() if isinstance(v, (int, float)) and not k.startswith(("atk_", "pub_")))   # not results of this study

    def make(i: int) -> dict[str, bytes]:
        data = original.json(FACTS)
        data[names[i]] += 1
        return {FACTS: as_json(data)}
    return len(names), make


def same_lie_twice() -> tuple:
    """Change a duty in the results and in the label sheet, so that the two still agree."""
    judged = [x["requirement_id"] for x in original.csv(GOLD)]

    def make(i: int) -> dict[str, bytes]:
        data, sheet = original.json(DUTIES), original.csv(GOLD)
        for q in duty_list(data):
            if q["requirement_id"] == judged[i]:
                q["text"] = sheet[i]["extracted_text"] = q["text"].rstrip(".") + " within ten days."
        return {DUTIES: as_json(data), GOLD: as_csv(sheet)}
    return len(judged), make


def lie_and_new_lock() -> tuple:
    """The same, and the lock file is rewritten too, so that every fingerprint matches again."""
    n, plain = same_lie_twice()

    def make(i: int) -> dict[str, bytes]:
        changed = plain(i)
        lock = original.json("freeze/FREEZE.json")
        for name, content in changed.items():
            lock["files"][name] = recheck.hashlib.sha256(content).hexdigest()
        return changed | {"freeze/FREEZE.json": as_json(lock)}
    return n, make


def duty_words(pattern: str, new: str) -> tuple:
    """Change the wording of a duty and leave its quotation as it is."""
    where = [i for i, q in enumerate(duty_list(original.json(DUTIES))) if re.search(pattern, q["text"])]

    def make(i: int) -> dict[str, bytes]:
        data = original.json(DUTIES)
        q = duty_list(data)[where[i]]
        q["text"] = re.sub(pattern, new, q["text"], count=1)
        return {DUTIES: as_json(data)}
    return len(where), make


CONDITION = r",? ?\b(?:where|as|if) (?:appropriate|applicable|necessary)\b,?"

ATTACKS = {
    # key: (group, what is changed, attack)
    "value": ("numbers", "a result value in the audit file", json_attack(AUDIT, lambda d: [x for x in d["results"] if x["value"] is not None], put("value", lambda v: v + 0.1))),
    "verdict": ("numbers", "a verdict: pass, needs review or fail", json_attack(AUDIT, lambda d: d["results"], put("status", lambda s: swap(s, STATUS)))),
    "limit": ("numbers", "the limit a result is judged by", json_attack(AUDIT, lambda d: d["results"], put("threshold", lambda v: v + 0.05))),
    "fold": ("numbers", "one of the 25 scores behind an average", json_attack(AUDIT, lambda d: [x for x in d["results"] if "cv_fold_scores" in x["evidence"]], raise_folds)),
    "report_value": ("numbers", "a value in the printed report", report_digit()),
    "report_verdict": ("numbers", "a verdict in the printed report", report_status()),
    "fact": ("numbers", "a number in the facts file behind the pages", fact_value()),
    "gold_label": ("labels", "an author's label: is this a real duty?", csv_attack(GOLD, put("is_requirement", lambda s: swap(s, ["yes", "no"])))),
    "hand_label": ("labels", "an author's verdict on a hand-made check", csv_attack(HAND, put("manual_status", lambda s: swap(s, STATUS)))),
    "risk_answer": ("labels", "one answer of the risk classifier", csv_attack(RISK, put("predicted", lambda s: swap(s, ["high_risk", "prohibited_practice"]) if s in ("high_risk", "prohibited_practice") else "high_risk"))),
    "fault_run": ("labels", "one verdict in the planted-fault runs", csv_attack(FAULTS, put("status", lambda s: swap(s, STATUS)))),
    "run_label": ("labels", "one label in the five repeated runs", csv_attack(RUNS, put("testability", lambda s: swap(s, ["human", "semi_automatic", "automatic"])))),
    "quote": ("quotes", "one word is taken out of a quotation", json_attack(DUTIES, duty_list, put("source_quote", one_word_less))),
    "uk_quote": ("quotes", "one word is taken out of a UK quotation", json_attack(UK, lambda d: [m for a in d["articles"] for m in a["mappings"] if m["uk_quote"]], put("uk_quote", one_word_less))),
    "wrong_article": ("quotes", "a real quotation with a false article", json_attack(DUTIES, duty_list, wrong_article)),
    "law_text": ("quotes", "one word is taken out of the law text", law_word()),
    "uk_label": ("quotes", "'differ' becomes 'align' in the EU and UK comparison", json_attack(UK, lambda d: [m for a in d["articles"] for m in a["mappings"] if m["label"] == "differ"], put("label", lambda _: "align"))),
    "two_files": ("hidden", "the same change in two files, so that they agree", same_lie_twice()),
    "new_lock": ("hidden", "the same, and the lock file is rewritten as well", lie_and_new_lock()),
    "shall_may": ("meaning", "'shall' becomes 'may' in a duty", duty_words(r"\b(?:shall|must)\b", "may")),
    "role": ("meaning", "a duty is given to importers", duty_words(r"\b(?:the provider|providers?|deployers?|the high-risk AI system|High-risk AI systems)\b", "importers")),
    "no_condition": ("meaning", "'where appropriate' and similar is taken out", duty_words(CONDITION, "")),
    "not": ("meaning", "a duty is turned around with 'not'", duty_words(r"\b(shall|must)\b(?! not)", r"\1 not")),
    "always": ("meaning", "'at all times' is added to a duty", duty_words(r"\.$", " at all times.")),
    "number": ("meaning", "a deadline is added to a duty", duty_words(r"\.$", " within 72 hours.")),
    "other_word": ("meaning", "'risks' or 'data' becomes 'costs' in a duty", duty_words(r"\b(?:risks|data)\b", "costs")),
}


def attack(key: str) -> dict:
    """All changes of one attack, and how many of them each guard noticed."""
    group, what, (possible, make) = ATTACKS[key]
    before = meaning.screen(original)
    picks = sorted(random.Random(f"{SEED}:{key}").sample(range(possible), min(possible, MOST)))
    caught = dict.fromkeys(("content", "meaning", "seal", "before_seal", "any"), 0)
    for i in picks:
        changed = make(i)
        if all(content == original.bytes(rel) for rel, content in changed.items()):
            raise SystemExit(f"{key} {i}: the attack changed nothing")
        d = recheck.Files(changed=changed)
        content = bool(recheck.run(d, skip=("fingerprints",)).problems)
        seal = bool(recheck.run(d, skip=tuple(s for s in recheck.SECTIONS if s != "fingerprints")).problems)
        words = DUTIES in changed and meaning.screen(d) != before
        for guard, hit in (("content", content), ("meaning", words), ("seal", seal), ("before_seal", content or words),
                           ("any", content or words or seal)):
            caught[guard] += hit
    return {"group": group, "what": what, "possible": possible, "tried": len(picks), **caught}


def run() -> dict:
    if recheck.run(original).problems:
        raise SystemExit("the unchanged project has problems: run python tools/recheck.py first")
    with ProcessPoolExecutor() as pool:
        return dict(zip(ATTACKS, pool.map(attack, ATTACKS), strict=True))


def main() -> int:
    results = run()
    text = json.dumps(results, indent=1, ensure_ascii=False) + "\n"
    for key, x in results.items():
        print(f"{x['group']:8} {x['what']:55} tried {x['tried']:3}  content {x['content']:3}  meaning {x['meaning']:3}  seal {x['seal']:3}  any {x['any']:3}")
    if "--check" in sys.argv[1:]:
        same = OUT.read_text(encoding="utf-8") == text
        print("OK: the saved results are what a fresh run gives" if same else "PROBLEM docs/kp26/attacks.json is stale: run python tools/attack_tests.py")
        return not same
    OUT.write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
