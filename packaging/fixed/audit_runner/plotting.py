# Corrected copy for the PyPI package, from 0.1.3 on (ISSUES #33). It takes the place of
# src/audit_runner/plotting.py, which made the frozen charts and stays as it is.
# Changed: colours for more than two models, a robustness scale that never cuts a score off,
# and a note in place of the importance chart for a model that SHAP cannot explain.
# With one or two explained models and scores from 0.4 to 0.8, the charts are the same as before.
"""Charts built from the audit results dict (the content of audit_results.json).

Every function takes the results dict and returns a matplotlib Figure, so the
same charts can be used in notebook 02 and in the generated report. Nothing
here recomputes a metric: the charts only draw numbers that are in the file.

Colour rules used throughout:
    - a model always has the same colour (blue = first model, orange = second, and so on),
      and from the third model on also its own marker
    - a group of a sensitive attribute uses a separate pair (aqua, violet)
    - text is always dark grey or black, never the series colour
"""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure

# --- Style constants (hex colour codes) ---
SURFACE = "#fcfcfb"          # chart background
INK = "#0b0b0b"              # titles
INK_SECONDARY = "#52514e"    # labels
INK_MUTED = "#898781"        # axis tick text
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
# One fixed colour and marker per model, in file order. The order keeps neighbours apart
# for colour-blind readers too. Models after the eighth are grey; their marker differs.
MODEL_COLOURS = ["#2a78d6", "#eb6834", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
MODEL_MARKERS = ["o", "o", "s", "^", "D", "v", "P", "X", "<", ">", "p", "h", "*", "d"]
GROUP_COLOURS = ["#1baf7a", "#6250d6"]     # one per group of a sensitive attribute
TOWARDS_FAVOURABLE = "#2a78d6"             # SHAP pushes towards approval
TOWARDS_UNFAVOURABLE = "#e34948"           # SHAP pushes towards rejection


def _index(output: dict) -> dict[str, dict]:
    """Lookup table: result_id -> result entry."""
    return {entry["result_id"]: entry for entry in output["results"]}


def _model_names(output: dict) -> list[str]:
    return list(output["run"]["models"])


def _look(m: int) -> tuple[str, str]:
    """Colour and marker of model number m, counted from 0."""
    colour = MODEL_COLOURS[m] if m < len(MODEL_COLOURS) else INK_MUTED
    return colour, MODEL_MARKERS[m % len(MODEL_MARKERS)]


def _pretty(name: str) -> str:
    """ "random_forest" -> "Random forest" """
    return name.replace("_", " ").capitalize()


def _style(ax, grid_axis: str = "y") -> None:
    """Apply the shared look to one set of axes."""
    ax.set_facecolor(SURFACE)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)                       # grid lines go behind the bars
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)       # remove the box around the plot
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=INK_MUTED, labelsize=9, length=0)
    ax.xaxis.label.set_color(INK_SECONDARY)
    ax.yaxis.label.set_color(INK_SECONDARY)
    ax.title.set_color(INK)


def _new_figure(n_cols: int, width: float, height: float, sharey: bool = True):
    fig, axes = plt.subplots(1, n_cols, figsize=(width, height), sharey=sharey, squeeze=False)
    fig.patch.set_facecolor(SURFACE)
    return fig, axes[0]   # axes[0] is the single row of panels


def _legend_above(fig: Figure, ax, per_row: int = 5) -> None:
    """One legend for the whole figure, placed above the panels so it never covers data."""
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(
        handles, labels, frameon=False, fontsize=9, labelcolor=INK_SECONDARY,
        loc="upper right", ncols=min(len(labels), per_row),
    )
    more_rows = (len(labels) - 1) // per_row
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.22 * more_rows / fig.get_figheight()))


def summary_table(output: dict) -> pd.DataFrame:
    """One row per check, one status column per scope (data / each model)."""
    rows = [
        {
            "check_id": e["check_id"],
            "scope": e["scope"],
            "cell": f"{'n/a' if e['value'] is None else format(e['value'], '.3f')} ({e['status']})",
        }
        for e in output["results"]
    ]
    table = pd.DataFrame(rows).pivot(index="check_id", columns="scope", values="cell")
    order = list(dict.fromkeys(e["check_id"] for e in output["results"]))   # keep file order
    return table.loc[order].fillna("")


def plot_fairness_by_group(output: dict, attribute: str) -> Figure:
    """Selection rate, TPR and FPR for each group. One panel per model."""
    index = _index(output)
    models = _model_names(output)
    measures = [
        ("selection_rate", "Selection rate"),
        ("true_positive_rate", "True positive rate"),
        ("false_positive_rate", "False positive rate"),
    ]
    fig, axes = _new_figure(len(models), 5.2 * len(models), 3.8)

    for ax, model in zip(axes, models):
        by_group = index[f"{model}:FAIR-01-{attribute}"]["evidence"]["by_group"]
        groups = sorted(by_group)
        width = 0.36
        for g, group in enumerate(groups):
            # Centre the bars of the two groups around each tick position.
            positions = [m + (g - (len(groups) - 1) / 2) * (width + 0.03) for m in range(len(measures))]
            heights = [by_group[group][key] for key, _ in measures]
            bars = ax.bar(
                positions,
                heights,
                width=width,
                color=GROUP_COLOURS[g % len(GROUP_COLOURS)],
                label=f"{group} (n={int(by_group[group]['n'])})",
            )
            ax.bar_label(bars, fmt="%.2f", fontsize=8, color=INK_SECONDARY, padding=2)
        ax.set_xticks(range(len(measures)), [label for _, label in measures])
        ax.set_ylim(0, 1.08)
        ax.set_title(_pretty(model), fontsize=11, loc="left")
        ax.legend(frameon=False, fontsize=8, labelcolor=INK_SECONDARY, loc="upper right")
        _style(ax)

    axes[0].set_ylabel("Rate (share of the group)")
    fig.suptitle(
        f"Model outcomes by {attribute} on the test set", x=0.01, ha="left", fontsize=12, color=INK
    )
    fig.tight_layout()
    return fig


def plot_fairness_gaps(output: dict) -> Figure:
    """The three gap metrics with 95% bootstrap intervals and heuristic thresholds."""
    index = _index(output)
    models = _model_names(output)
    attributes = output["config"]["sensitive_attributes"]
    metrics = [
        ("FAIR-01", "Selection rate ratio\n(higher is more equal)"),
        ("FAIR-02", "Demographic parity difference\n(lower is more equal)"),
        ("FAIR-03", "Equalised odds difference\n(lower is more equal)"),
    ]
    # Taller, and the models closer together, when there are more than two.
    fig, axes = _new_figure(len(metrics), 13, 3.4 + 0.5 * max(0, len(models) - 2))
    step = min(0.28, 0.8 / len(models))

    for ax, (check, title) in zip(axes, metrics):
        threshold = None
        for a, attribute in enumerate(attributes):
            for m, model in enumerate(models):
                entry = index[f"{model}:{check}-{attribute}"]
                threshold = entry["threshold"]
                y = a + (m - (len(models) - 1) / 2) * step     # offset the models slightly
                low, high = entry["evidence"]["ci_low"], entry["evidence"]["ci_high"]
                colour, marker = _look(m)
                ax.plot([low, high], [y, y], color=colour, linewidth=2, solid_capstyle="round")
                ax.plot(
                    entry["value"], y, marker, color=colour, markersize=8,
                    markeredgecolor=SURFACE, markeredgewidth=1.5,
                    label=_pretty(model) if a == 0 else None,
                )
        ax.axvline(threshold, color=INK_MUTED, linewidth=1, linestyle=(0, (4, 3)))
        ax.annotate(
            f"heuristic {threshold:g}", xy=(threshold, 1), xycoords=("data", "axes fraction"),
            xytext=(3, -2), textcoords="offset points", va="top", fontsize=8, color=INK_MUTED,
        )
        ax.set_yticks(range(len(attributes)), attributes)
        ax.set_ylim(len(attributes) - 0.5, -0.5)
        ax.set_title(title, fontsize=10, loc="left")
        _style(ax, grid_axis="x")

    fig.suptitle(
        "Fairness gaps with 95% bootstrap intervals", x=0.01, ha="left", fontsize=12, color=INK
    )
    _legend_above(fig, axes[0])
    return fig


def plot_robustness(output: dict) -> Figure:
    """Score against disturbance level. Left: noise. Right: missing values."""
    index = _index(output)
    models = _model_names(output)
    metric = output["config"]["robustness_metric"]
    panels = [
        ("ROB-01", "Gaussian noise on numeric features", "Noise level (multiple of each feature's std)"),
        ("ROB-02", "Random missing values", "Share of feature cells missing"),
    ]
    fig, axes = _new_figure(len(panels), 11, 3.9)
    seen = []   # every score drawn, with its error bar, to choose the scale below

    for ax, (check, title, xlabel) in zip(axes, panels):
        failed = []
        for m, model in enumerate(models):
            colour, marker = _look(m)
            evidence = index[f"{model}:{check}"]["evidence"]
            levels = evidence.get("by_level")
            if not levels:
                failed.append(_pretty(model))
                # Still mark the undisturbed score so the model is not missing from the panel.
                ax.plot(0, evidence["baseline_score"], marker, color=colour, markersize=8,
                        markeredgecolor=SURFACE, markeredgewidth=1.5, label=_pretty(model))
                seen.append(evidence["baseline_score"])
                continue
            xs = [0.0] + [row["level"] for row in levels]
            means = [evidence["baseline_score"]] + [row["mean_score"] for row in levels]
            stds = [0.0] + [row["std_score"] for row in levels]
            seen += [mean - std for mean, std in zip(means, stds)] + [mean + std for mean, std in zip(means, stds)]
            ax.errorbar(
                xs, means, yerr=stds, color=colour, linewidth=2, marker=marker,
                markersize=8, markeredgecolor=SURFACE, markeredgewidth=1.5, capsize=3,
                label=_pretty(model),
            )
        if failed:
            ax.text(
                0.98, 0.06,
                f"{', '.join(failed)}: raises an error on\nmissing inputs, so only the clean score is shown",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color=INK_SECONDARY,
            )
        ax.set_title(title, fontsize=11, loc="left")
        ax.set_xlabel(xlabel)
        if len(models) <= 2:
            ax.legend(frameon=False, fontsize=8, labelcolor=INK_SECONDARY, loc="upper right")
        _style(ax)

    # The panels share one scale: 0.4 to 0.8, or wider when a score lies outside it.
    axes[0].set_ylim(
        0.4 if min(seen) >= 0.4 else math.floor(min(seen) * 10 - 0.2) / 10,
        0.8 if max(seen) <= 0.8 else math.ceil(max(seen) * 10 + 0.2) / 10,
    )

    axes[0].set_ylabel(f"{metric.replace('_', ' ')} (mean, bars show ±1 std)")
    fig.suptitle("Performance under input disturbance", x=0.01, ha="left", fontsize=12, color=INK)
    if len(models) > 2:   # above the panels, where it covers no line
        _legend_above(fig, axes[0])
    else:
        fig.tight_layout()
    return fig


def plot_shap_importance(output: dict, top_n: int = 10) -> Figure:
    """Share of total mean |SHAP| for the top features. One panel per model."""
    index = _index(output)
    models = _model_names(output)
    fig, axes = _new_figure(len(models), 5.6 * len(models), 4.2, sharey=False)

    for m, (ax, model) in enumerate(zip(axes, models)):
        ax.set_title(_pretty(model), fontsize=11, loc="left")
        shares = index[f"{model}:EXP-01"]["evidence"].get("global_importance_share")
        if not shares:   # the reason is in the results file and in the report
            ax.text(0.5, 0.5, "SHAP could not explain\nthis model", transform=ax.transAxes,
                    ha="center", va="center", fontsize=9, color=INK_SECONDARY)
            _style(ax, grid_axis="x")
            ax.set_xticks([])
            ax.set_yticks([])
            continue
        top = list(shares.items())[:top_n][::-1]     # [::-1] reverses, so the largest is drawn on top
        names = [name for name, _ in top]
        values = [value for _, value in top]
        bars = ax.barh(names, values, color=_look(m)[0], height=0.62)
        ax.bar_label(bars, fmt="%.2f", fontsize=8, color=INK_SECONDARY, padding=3)
        ax.set_xlim(0, max(values) * 1.18)
        ax.set_xlabel("Share of total mean |SHAP|")
        _style(ax, grid_axis="x")
        ax.tick_params(axis="y", colors=INK_SECONDARY)

    fig.suptitle(
        f"Global feature importance (top {top_n})", x=0.01, ha="left", fontsize=12, color=INK
    )
    fig.tight_layout()
    return fig


def plot_local_cases(output: dict, model: str) -> Figure:
    """Top SHAP contributions for the three local cases of one model."""
    evidence = _index(output)[f"{model}:EXP-01"]["evidence"]
    cases = evidence["local_cases"]
    fig, axes = _new_figure(len(cases), 5.8 * len(cases), 3.8, sharey=False)

    def shorten(text: str, limit: int = 30) -> str:
        """Cut long labels so they fit beside the bars."""
        return text if len(text) <= limit else text[: limit - 1] + "…"

    for ax, case in zip(axes, cases):
        contributions = case["top_contributions"][::-1]
        labels = [shorten(f"{c['feature']} = {c['feature_value']}") for c in contributions]
        values = [c["shap_value"] for c in contributions]
        colours = [TOWARDS_FAVOURABLE if v >= 0 else TOWARDS_UNFAVOURABLE for v in values]
        ax.barh(labels, values, color=colours, height=0.62)
        ax.axvline(0, color=AXIS, linewidth=1)
        ax.set_title(
            f"{case['case'].capitalize()}\n"
            f"P(approve) {case['predicted_probability_favourable']:.2f}, true: {case['true_label']}",
            fontsize=9.5, loc="left",
        )
        ax.set_xlabel(f"SHAP value ({evidence['shap_units']})")
        _style(ax, grid_axis="x")
        ax.tick_params(axis="y", colors=INK_SECONDARY, labelsize=8)

    # A shared legend explaining the two bar colours (direction is also shown by the sign).
    handles = [
        plt.Rectangle((0, 0), 1, 1, color=TOWARDS_FAVOURABLE),
        plt.Rectangle((0, 0), 1, 1, color=TOWARDS_UNFAVOURABLE),
    ]
    fig.legend(
        handles, ["pushes towards approval (+)", "pushes towards rejection (−)"],
        frameon=False, fontsize=8, labelcolor=INK_SECONDARY, loc="lower center", ncols=2,
    )
    fig.suptitle(
        f"Local explanations: {_pretty(model)}", x=0.01, ha="left", fontsize=12, color=INK
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return fig


# Public name for the shared axis styling, for charts drawn outside this module
# (for example in notebook 04).
apply_style = _style


def plot_detection(summary: pd.DataFrame, check_ids: list[str], fault: str, title: str) -> Figure:
    """Grouped bars: clean false-alarm rate next to the detection rate at each fault strength.

    `summary` is the table from evaluation.seeded_faults.summarise_detection.
    """
    import numpy as np

    severities = sorted(summary.loc[summary["scenario"] == fault, "severity"].unique())
    series = [("clean", 0.0, "clean (false alarms)", INK_MUTED)]
    # Two blues, light then dark: a stronger fault gets a darker bar.
    for severity, colour in zip(severities, ["#86b6ef", "#1c5cab"]):
        series.append((fault, severity, f"fault strength {severity:g}", colour))

    fig, ax = plt.subplots(figsize=(9, 3.6))
    fig.patch.set_facecolor(SURFACE)
    width = 0.26
    for position, (scenario, severity, label, colour) in enumerate(series):
        rows = summary[(summary["scenario"] == scenario) & (summary["severity"] == severity)].set_index("check_id")
        heights = [rows.loc[check_id, "detection_rate"] for check_id in check_ids]
        xs = np.arange(len(check_ids)) + (position - 1) * (width + 0.02)
        bars = ax.bar(xs, heights, width=width, color=colour, label=label)
        ax.bar_label(bars, fmt="%.2f", fontsize=8, color=INK_SECONDARY, padding=2)
    ax.set_xticks(np.arange(len(check_ids)), check_ids)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Share of runs with status fail")
    ax.set_title(title, loc="left", fontsize=11)
    ax.legend(frameon=False, fontsize=8, labelcolor=INK_SECONDARY, loc="upper left", ncols=3)
    _style(ax)
    fig.tight_layout()
    return fig
