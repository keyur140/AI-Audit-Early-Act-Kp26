"""One function that produces the full report from the files on disk.

Reads:   results/audit_results.json          (required)
         regulations/clean/*.jsonl            (required)
         results/requirements.json            (optional, from the extractor)
         results/risk_classification.json     (optional, from the classifier)
Writes:  reports/audit_report.md, .html, .pdf
         reports/audit_report_verification.json
         reports/figures/*.png
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")   # draw charts to files without opening a window
import matplotlib.pyplot as plt

from audit_runner import plotting
from regulation_mapper.build import load_all_chunks
from regulation_mapper.chunk import Chunk
from regulation_mapper.extract import load_extraction
from regulation_mapper.llm import LLMClient
from regulation_mapper.retrieval import Retriever

from .linking import group_results
from .render import write_all
from .report import ReportInputs, build_report
from .verify import verify_report


def find_uk_related(
    audit_output: dict, chunks: list[Chunk], retriever: Retriever, per_requirement: int = 2
) -> dict[str, list[Chunk]]:
    """For each requirement reference, the UK chunks most similar to its EU text."""
    chunks_by_id = {chunk.chunk_id: chunk for chunk in chunks}
    related = {}
    for group in group_results(audit_output, chunks_by_id):
        if not group.chunks:
            continue
        query = " ".join(chunk.text for chunk in group.chunks)[:1000]
        hits = retriever.search(query, k=per_requirement, jurisdiction="UK")
        related[group.requirement_ref] = [hit.chunk for hit in hits]
    return related


def save_figures(audit_output: dict, figure_dir: Path) -> dict[str, str]:
    """Save the three summary charts stacked into ONE image.

    Returns {caption: path relative to the report folder}.

    Why one image: the PDF converter (xhtml2pdf) repeated the first image in
    place of later ones when a page had several, so the report uses a single
    combined picture. The separate charts are also saved for use elsewhere.
    """
    from PIL import Image   # Pillow, installed with matplotlib

    figure_dir.mkdir(parents=True, exist_ok=True)
    charts = [
        ("fairness_gaps.png", plotting.plot_fairness_gaps),
        ("robustness.png", plotting.plot_robustness),
        ("shap_importance.png", plotting.plot_shap_importance),
    ]
    images = []
    for file_name, draw in charts:
        figure = draw(audit_output)
        figure.savefig(figure_dir / file_name, dpi=130)
        plt.close(figure)   # free the memory the figure holds
        images.append(Image.open(figure_dir / file_name).convert("RGB"))

    # Paste the charts one under another on a canvas as wide as the widest chart.
    width = max(image.width for image in images)
    height = sum(image.height for image in images)
    canvas = Image.new("RGB", (width, height), plotting.SURFACE)
    top = 0
    for image in images:
        canvas.paste(image, (0, top))
        top += image.height
    canvas.save(figure_dir / "summary_charts.png")

    caption = "Summary charts: fairness gaps, performance under disturbance, feature importance"
    return {caption: "figures/summary_charts.png"}


def generate_report(
    project_root: str | Path = ".",
    retriever: Retriever | None = None,
    llm: LLMClient | None = None,
) -> dict:
    """Build, write and verify the report. Returns the verification result.

    Args:
        project_root: Folder holding results/, regulations/ and reports/.
        retriever: If given, related UK passages are added to each section.
        llm: If given, the LLM writes the narrative sentences (still verified).
    """
    root = Path(project_root)
    audit_output = json.loads((root / "results" / "audit_results.json").read_text(encoding="utf-8"))
    chunks = load_all_chunks(root / "regulations")

    requirements_file = root / "results" / "requirements.json"
    extraction = load_extraction(requirements_file) if requirements_file.exists() else None
    risk_file = root / "results" / "risk_classification.json"
    risk = json.loads(risk_file.read_text(encoding="utf-8")) if risk_file.exists() else None

    applicability_decisions = {}
    profile_file = root / "data" / "processed" / "system_profile.json"
    if extraction and profile_file.exists():
        from regulation_mapper import applicability

        applicability_decisions = applicability.assess(
            extraction, {chunk.chunk_id: chunk for chunk in chunks}, applicability.load_profile(profile_file)
        )
        applicability.save(applicability_decisions, root / "results" / "applicability.json")

    uk_comparison = None
    comparison_file = root / "results" / "uk_comparison.json"
    if comparison_file.exists():
        from regulation_mapper.compare_uk import load_comparison

        uk_comparison = load_comparison(comparison_file)

    report_dir = root / "reports"
    inputs = ReportInputs(
        uk_comparison=uk_comparison,
        applicability=applicability_decisions,
        audit_output=audit_output,
        chunks=chunks,
        extraction=extraction,
        risk=risk,
        uk_related=find_uk_related(audit_output, chunks, retriever) if retriever else {},
        figures=save_figures(audit_output, report_dir / "figures"),
        llm=llm,
    )
    markdown_text, info = build_report(inputs)
    paths = write_all(markdown_text, report_dir)

    # Verify what was actually written to disk, not the in-memory text.
    written = paths["md"].read_text(encoding="utf-8")
    verification = verify_report(
        written, audit_output, chunks, extraction, uk_comparison, applicability_decisions
    )
    verification["build"] = info
    verification["files"] = {ext: path.name for ext, path in paths.items()}
    (report_dir / "audit_report_verification.json").write_text(
        json.dumps(verification, indent=2), encoding="utf-8"
    )
    return verification
