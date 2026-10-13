"""Downloading the official documents and recording where they came from.

Every file is saved unchanged under regulations/raw/. For each download a
manifest (regulations/raw/manifest.json) records the URL, the access date and a
SHA-256 hash of the bytes, and regulations/SOURCES.md is rewritten from it.

Rule for this project: regulation text is only ever taken from these files.
Nothing in the pipeline writes regulation text from memory.

Note on the EU AI Act: the EUR-Lex website answers automated requests with a
browser challenge instead of the document. The same Official Journal document
is served by the EU Publications Office repository ("Cellar"), which is the
store behind EUR-Lex, under the regulation's CELEX number. That is what is
downloaded here. The EUR-Lex address is recorded alongside it so a person can
compare the two in a browser.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import requests

# Some sites refuse requests that do not look like they come from a browser.
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"
)

ICO_BASE = (
    "https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/"
    "artificial-intelligence/guidance-on-ai-and-data-protection/"
)
# The chapters of the ICO guidance, as linked from its contents page.
ICO_PAGES = (
    "about-this-guidance/",
    "what-are-the-accountability-and-governance-implications-of-ai/",
    "how-do-we-ensure-transparency-in-ai/",
    "how-do-we-ensure-lawfulness-in-ai/",
    "what-do-we-need-to-know-about-accuracy-and-statistical-accuracy/",
    "how-do-we-ensure-fairness-in-ai/",
    "how-do-we-ensure-fairness-in-ai/what-about-fairness-bias-and-discrimination/",
    "how-do-we-ensure-fairness-in-ai/what-is-the-impact-of-article-22-of-the-uk-gdpr-on-fairness/",
    "how-should-we-assess-security-and-data-minimisation-in-ai/",
    "how-do-we-ensure-individual-rights-in-our-ai-systems/",
    "annex-a-fairness-in-the-ai-lifecycle/",
    "glossary/",
)


@dataclass
class Document:
    """One file to download."""

    file_name: str                 # name under regulations/raw/<source_id>/
    download_url: str              # where the bytes are fetched from
    headers: dict[str, str] = field(default_factory=dict)


@dataclass
class Source:
    """One official source, made of one or more documents."""

    source_id: str
    title: str
    publisher: str
    jurisdiction: str
    official_url: str              # the page a person should cite and open
    licence: str
    documents: list[Document]
    note: str = ""


SOURCES = [
    Source(
        source_id="eu_ai_act",
        title=(
            "Regulation (EU) 2024/1689 of the European Parliament and of the Council "
            "of 13 June 2024 (Artificial Intelligence Act)"
        ),
        publisher="Official Journal of the European Union (EUR-Lex / EU Publications Office)",
        jurisdiction="EU",
        official_url="https://eur-lex.europa.eu/eli/reg/2024/1689/oj",
        licence="EU legal texts may be reused; check the EUR-Lex legal notice before redistribution.",
        documents=[
            Document(
                file_name="32024R1689_EN.xhtml",
                download_url="http://publications.europa.eu/resource/celex/32024R1689",
                headers={"Accept": "application/xhtml+xml", "Accept-Language": "en"},
            )
        ],
        note=(
            "English Official Journal version (OJ L, 2024/1689, 12.7.2024), fetched from "
            "the EU Publications Office repository by CELEX number 32024R1689 because the "
            "EUR-Lex website blocks automated downloads. Later corrigenda or amendments are "
            "not included."
        ),
    ),
    Source(
        source_id="uk_ai_white_paper",
        title="A pro-innovation approach to AI regulation (white paper)",
        publisher="UK Government, Department for Science, Innovation and Technology",
        jurisdiction="UK",
        official_url=(
            "https://www.gov.uk/government/publications/"
            "ai-regulation-a-pro-innovation-approach/white-paper"
        ),
        licence="Open Government Licence v3.0 (check the page footer).",
        documents=[
            Document(
                file_name="white-paper.json",
                download_url=(
                    "https://www.gov.uk/api/content/government/publications/"
                    "ai-regulation-a-pro-innovation-approach/white-paper"
                ),
            )
        ],
        note=(
            "Fetched from the GOV.UK content API, which returns the same HTML body as the "
            "web page. This is a 2023 policy paper setting out a proposed approach. It is "
            "not legislation, and UK policy may have moved on since."
        ),
    ),
    Source(
        source_id="ico_ai_guidance",
        title="Guidance on AI and data protection",
        publisher="Information Commissioner's Office (ICO)",
        jurisdiction="UK",
        official_url=ICO_BASE,
        licence="Open Government Licence v3.0 (check the ICO copyright page).",
        documents=[
            Document(file_name=page.strip("/").replace("/", "__") + ".html", download_url=ICO_BASE + page)
            for page in ICO_PAGES
        ],
        note=(
            "One file per chapter. The ICO pages state that this guidance is under review "
            "following the Data (Use and Access) Act and may change."
        ),
    ),
]


def download_all(regulations_dir: str | Path, pause_seconds: float = 1.0) -> list[dict]:
    """Download every document, save it, and write the manifest and SOURCES.md.

    Returns the manifest: one dict per downloaded file.
    """
    regulations_dir = Path(regulations_dir)
    manifest: list[dict] = []

    for source in SOURCES:
        folder = regulations_dir / "raw" / source.source_id
        folder.mkdir(parents=True, exist_ok=True)
        for document in source.documents:
            headers = {"User-Agent": USER_AGENT, **document.headers}   # ** merges the two dicts
            response = requests.get(document.download_url, headers=headers, timeout=120)
            response.raise_for_status()          # stop with an error on 4xx / 5xx
            if response.status_code != 200 or not response.content:
                raise RuntimeError(
                    f"{document.download_url} returned status {response.status_code} "
                    f"with {len(response.content)} bytes; expected a 200 with content."
                )
            (folder / document.file_name).write_bytes(response.content)
            manifest.append(
                {
                    "source_id": source.source_id,
                    "file": f"raw/{source.source_id}/{document.file_name}",
                    "download_url": document.download_url,
                    "final_url": response.url,   # after any redirects
                    "accessed_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "bytes": len(response.content),
                    "sha256": hashlib.sha256(response.content).hexdigest(),
                }
            )
            time.sleep(pause_seconds)            # be polite to the servers

    (regulations_dir / "raw" / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    write_sources_md(regulations_dir, manifest)
    return manifest


def write_sources_md(regulations_dir: str | Path, manifest: list[dict]) -> None:
    """Write regulations/SOURCES.md from the manifest."""
    lines = [
        "# Sources",
        "",
        "Every regulation and guidance text used by this project was downloaded from the",
        "official source listed here. This file is generated by",
        "`src/regulation_mapper/sources.py`; do not edit it by hand.",
        "",
        "The raw downloads are in `regulations/raw/` and are never edited. Hashes and exact",
        "timestamps are in `regulations/raw/manifest.json`.",
        "",
    ]
    for source in SOURCES:
        entries = [m for m in manifest if m["source_id"] == source.source_id]
        if not entries:
            continue
        accessed = sorted({m["accessed_at_utc"][:10] for m in entries})   # the date part only
        lines += [
            f"## {source.title}",
            "",
            f"- Source id: `{source.source_id}`",
            f"- Publisher: {source.publisher}",
            f"- Jurisdiction: {source.jurisdiction}",
            f"- Official URL: <{source.official_url}>",
            f"- Accessed: {', '.join(accessed)} (UTC)",
            f"- Licence: {source.licence}",
            f"- Note: {source.note}",
            "",
            "| File | Downloaded from | Bytes | SHA-256 (first 16) |",
            "|---|---|---|---|",
        ]
        for m in entries:
            lines.append(
                f"| `{m['file']}` | <{m['download_url']}> | {m['bytes']} | `{m['sha256'][:16]}` |"
            )
        lines.append("")
    (Path(regulations_dir) / "SOURCES.md").write_text("\n".join(lines), encoding="utf-8")
