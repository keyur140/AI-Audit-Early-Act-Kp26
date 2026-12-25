# AI AUDIT ACT KP26: what could go wrong, and what stops it

**Author:** KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent) · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)  
*Conducted independently; not an official Brunel University London project.*

> **In easy words:** we asked "how could someone, or some mistake, make this study say something false?" Each line is one way, what stands in its way, and what is still open.

| What could go wrong | What stands in its way | Still open |
|---|---|---|
| The language model invents a quote | Code looks every quote up, word for word, in the passage it names | A genuine quote with a wrong conclusion |
| The model writes a sentence that goes further than the law | A word screen for "shall" and "may", actors, conditions and numbers ([`ATTACKS.md`](ATTACKS.md)); the author read a random sample | Changes the word lists do not know. A person has to read |
| The model writes a wrong number into the report | Code puts in every number; a checker refuses a sentence with any other number | |
| A page or the report is edited by hand | Every number is traced to a fact, and CI builds the pages again | Wrong words around a right number |
| A result, label or law text is changed later | Fingerprints, a lock file, one published root, and a second checker | The root must also stand somewhere the author cannot change |
| The first program has a mistake | A second program with its own formulas ([`tools/recheck.py`](../tools/recheck.py)), tested on known answers | Both were written in the same lab |
| The law changes | A list of changed passages and a date check ([`LAW_VERSION.md`](LAW_VERSION.md)) | It has to be kept up to date by a person |
| Instructions hidden in a downloaded text steer the model | Only official texts, each with a fingerprint. Answers must fit a fixed form, quote a passage that was shown and use its id. The model cannot run code | **Not tested.** Needs new model runs |
| A harmful software package | A lock file with exact versions, a parts list ([`sbom.cdx.json`](../sbom.cdx.json)), a monthly look-up of known problems, pinned GitHub Actions | The lock file has versions, not fingerprints |
| A key leaks | Keys live only in `.env`, which git ignores; the package tool stops if a file seems to hold one | |
| Someone uses a "pass" as a legal certificate | [`RESPONSIBLE_USE.md`](../RESPONSIBLE_USE.md), [`CLAIMS.md`](CLAIMS.md) and a notice in every report | We cannot stop misuse, only say it clearly |
