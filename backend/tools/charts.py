import io
import base64
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

from db import query
from tools import capture
from tools.utils import find_function, find_level

_METRIC_PREFIX = {
    ("base_salary", "cfy"): "market__5_cfy_base_salary",
    ("total_cash", "cfy"): "market__98_cfy_total_cash",
    ("total_compensation", "cfy"): "market__152_cfy_total_compensation",
    ("base_salary", "lfy"): "market__1_lfy_base_salary",
}

_LEVEL_ORDER = [
    "Entry (P1)", "Developing (P2)", "Career (P3)", "Advanced (P4)",
    "Expert (P5)", "Principal (P6)", "Distinguished (P7)",
    "Entry (F1)", "Intermediate (F2)", "Experienced (F3)", "Advanced (F4)",
    "Expert (F5)", "Senior Expert (F6)", "Managing Expert (F7)",
    "Supervisor (M1)", "Sr Supervisor (M2)", "Manager (M3)", "Sr Manager (M4)",
    "Director (M5)", "Senior Director (M6)",
    "Executive 1 (E1)", "Executive 2 (E2)", "Executive 3 (E3)",
    "Executive 4 (E4)", "Executive 5 (E5)", "Executive 6 (E6)",
    "Entry (S1)", "Intermediate (S2)", "Senior (S3)", "Highly Skilled (S4)", "Specialist (S5)",
]


def _b64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()


def _money_formatter(x, _):
    if x >= 1_000_000:
        return f"${x/1_000_000:.1f}M"
    if x >= 1_000:
        return f"${x/1_000:.0f}K"
    return f"${x:.0f}"


def _apply_style(ax, title: str):
    ax.set_title(title, fontsize=11, fontweight="bold", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=8)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_money_formatter))


def get_salary_overview_chart(
    function: str,
    metric: str = "base_salary",
    percentile: int = 50,
) -> dict:
    """Bar chart of CFY salary by job level for a function. metric: base_salary|total_cash|total_compensation. percentile: 25|50|75|90."""
    function = find_function(function)
    prefix = _METRIC_PREFIX.get((metric, "cfy"), _METRIC_PREFIX[("base_salary", "cfy")])
    suffix = {25: "25th_percentile", 50: "50th_percentile", 75: "75th_percentile", 90: "90th_percentile"}
    col = f"{prefix}_{suffix.get(percentile, '50th_percentile')}"

    rows = query(
        f"""
        SELECT job_level, AVG(CAST({col} AS REAL)) AS val
        FROM compensation_data
        WHERE job_function = ?
          AND {col} IS NOT NULL AND {col} != ''
          AND job_level NOT LIKE '%Roll-Up%'
        GROUP BY job_level
        """,
        (function,),
    )

    if not rows:
        return capture({"type": "insight", "label": "No Chart Data", "text": f"No data for {function}."})

    order_map = {lvl: i for i, lvl in enumerate(_LEVEL_ORDER)}
    rows.sort(key=lambda r: order_map.get(r["job_level"], 999))
    levels = [r["job_level"] for r in rows]
    vals = [r["val"] or 0 for r in rows]

    fig, ax = plt.subplots(figsize=(max(8, len(levels) * 0.7), 5))
    colors = plt.cm.Blues(np.linspace(0.4, 0.85, len(levels)))
    bars = ax.bar(range(len(levels)), vals, color=colors, edgecolor="white", linewidth=0.5)
    ax.set_xticks(range(len(levels)))
    ax.set_xticklabels(levels, rotation=45, ha="right", fontsize=7)

    for bar, v in zip(bars, vals):
        if v:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(vals) * 0.01,
                    _money_formatter(v, None), ha="center", va="bottom", fontsize=7)

    label = metric.replace("_", " ").title()
    _apply_style(ax, f"{function} — {label} P{percentile} by Level (CFY)")
    ax.set_ylabel(f"{label}", fontsize=9)
    fig.tight_layout()

    return capture({
        "type": "chart",
        "title": f"{function} — {label} P{percentile} Overview",
        "image_b64": _b64(fig),
        "alt_text": f"Bar chart of {function} {label} P{percentile} by job level",
    })


def get_comparison_chart(
    function_a: str,
    function_b: str,
    metric: str = "base_salary",
    percentile: int = 50,
) -> dict:
    """Grouped bar chart comparing two functions across shared job levels. metric: base_salary|total_cash|total_compensation. percentile: 25|50|75|90."""
    function_a = find_function(function_a)
    function_b = find_function(function_b)
    prefix = _METRIC_PREFIX.get((metric, "cfy"), _METRIC_PREFIX[("base_salary", "cfy")])
    suffix = {25: "25th_percentile", 50: "50th_percentile", 75: "75th_percentile", 90: "90th_percentile"}
    col = f"{prefix}_{suffix.get(percentile, '50th_percentile')}"

    rows = query(
        f"""
        SELECT job_function, job_level, AVG(CAST({col} AS REAL)) AS val
        FROM compensation_data
        WHERE job_function IN (?, ?)
          AND {col} IS NOT NULL AND {col} != ''
          AND job_level NOT LIKE '%Roll-Up%'
        GROUP BY job_function, job_level
        """,
        (function_a, function_b),
    )

    if not rows:
        return capture({"type": "insight", "label": "No Chart Data", "text": "No comparison data found."})

    levels_a = {r["job_level"]: r["val"] for r in rows if r["job_function"] == function_a}
    levels_b = {r["job_level"]: r["val"] for r in rows if r["job_function"] == function_b}
    shared = sorted(set(levels_a) & set(levels_b), key=lambda l: _LEVEL_ORDER.index(l) if l in _LEVEL_ORDER else 999)

    if not shared:
        return capture({"type": "insight", "label": "No Shared Levels", "text": f"{function_a} and {function_b} have no levels in common."})

    x = np.arange(len(shared))
    width = 0.35
    fig, ax = plt.subplots(figsize=(max(8, len(shared) * 1.0), 5))
    ax.bar(x - width / 2, [levels_a[l] for l in shared], width, label=function_a, color="#2563EB", alpha=0.85)
    ax.bar(x + width / 2, [levels_b[l] for l in shared], width, label=function_b, color="#16A34A", alpha=0.85)
    ax.set_xticks(x)
    ax.set_xticklabels(shared, rotation=45, ha="right", fontsize=7)
    ax.legend(fontsize=9)

    label = metric.replace("_", " ").title()
    _apply_style(ax, f"{function_a} vs {function_b} — {label} P{percentile} (CFY)")
    ax.set_ylabel(label, fontsize=9)
    fig.tight_layout()

    return capture({
        "type": "chart",
        "title": f"{function_a} vs {function_b} — {label} P{percentile}",
        "image_b64": _b64(fig),
        "alt_text": f"Grouped bar chart comparing {function_a} and {function_b} {label} P{percentile}",
    })


def get_pay_range_chart(
    function: str,
    level: str,
    metric: str = "base_salary",
) -> dict:
    """Horizontal band chart showing P25-P90 salary ranges per role for a function and level. metric: base_salary|total_cash|total_compensation."""
    function = find_function(function)
    level = find_level(level)
    prefix = _METRIC_PREFIX.get((metric, "cfy"), _METRIC_PREFIX[("base_salary", "cfy")])

    rows = query(
        f"""
        SELECT job_title,
               CAST({prefix}_25th_percentile AS REAL) AS p25,
               CAST({prefix}_50th_percentile AS REAL) AS p50,
               CAST({prefix}_75th_percentile AS REAL) AS p75,
               CAST({prefix}_90th_percentile AS REAL) AS p90
        FROM compensation_data
        WHERE job_function = ? AND job_level = ?
          AND job_area NOT LIKE '%Roll-Up%'
          AND job_focus NOT LIKE '%Roll-Up%'
          AND {prefix}_50th_percentile IS NOT NULL AND {prefix}_50th_percentile != ''
        ORDER BY {prefix}_50th_percentile DESC
        LIMIT 20
        """,
        (function, level),
    )

    if not rows:
        return capture({"type": "insight", "label": "No Chart Data", "text": f"No pay range data for {function} / {level}."})

    titles = [r["job_title"] for r in rows]
    p25 = [r["p25"] or 0 for r in rows]
    p50 = [r["p50"] or 0 for r in rows]
    p75 = [r["p75"] or 0 for r in rows]
    p90 = [r["p90"] or 0 for r in rows]

    y = np.arange(len(titles))
    fig, ax = plt.subplots(figsize=(9, max(5, len(titles) * 0.45)))

    ax.barh(y, [p90[i] - p25[i] for i in range(len(y))], left=p25, height=0.5, color="#BFDBFE", label="P25–P90")
    ax.barh(y, [p75[i] - p25[i] for i in range(len(y))], left=p25, height=0.5, color="#3B82F6", alpha=0.6, label="P25–P75")
    ax.scatter(p50, y, color="#1E40AF", zorder=5, s=40, label="P50")

    ax.set_yticks(y)
    ax.set_yticklabels(titles, fontsize=7)
    ax.legend(fontsize=8, loc="lower right")

    label = metric.replace("_", " ").title()
    _apply_style(ax, f"{function} — {level} | {label} Pay Ranges (CFY)")
    ax.set_xlabel(label, fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(_money_formatter))
    fig.tight_layout()

    return capture({
        "type": "chart",
        "title": f"{function} — {level} Pay Ranges",
        "image_b64": _b64(fig),
        "alt_text": f"Horizontal band chart showing pay ranges for {function} {level} roles",
    })


def get_progression_chart(
    function: str,
    metric: str = "base_salary",
) -> dict:
    """Line/area chart of salary progression across levels for a function. metric: base_salary|total_cash|total_compensation."""
    function = find_function(function)
    prefix = _METRIC_PREFIX.get((metric, "cfy"), _METRIC_PREFIX[("base_salary", "cfy")])

    rows = query(
        f"""
        SELECT job_level,
               AVG(CAST({prefix}_25th_percentile AS REAL)) AS p25,
               AVG(CAST({prefix}_50th_percentile AS REAL)) AS p50,
               AVG(CAST({prefix}_75th_percentile AS REAL)) AS p75
        FROM compensation_data
        WHERE job_function = ?
          AND {prefix}_50th_percentile IS NOT NULL AND {prefix}_50th_percentile != ''
          AND job_level NOT LIKE '%Roll-Up%'
        GROUP BY job_level
        """,
        (function,),
    )

    if not rows:
        return capture({"type": "insight", "label": "No Chart Data", "text": f"No progression data for {function}."})

    order_map = {lvl: i for i, lvl in enumerate(_LEVEL_ORDER)}
    rows.sort(key=lambda r: order_map.get(r["job_level"], 999))
    levels = [r["job_level"] for r in rows]
    p25 = [r["p25"] or 0 for r in rows]
    p50 = [r["p50"] or 0 for r in rows]
    p75 = [r["p75"] or 0 for r in rows]

    x = np.arange(len(levels))
    fig, ax = plt.subplots(figsize=(max(8, len(levels) * 0.8), 5))

    ax.fill_between(x, p25, p75, alpha=0.2, color="#2563EB", label="P25–P75 range")
    ax.plot(x, p50, "o-", color="#2563EB", linewidth=2, markersize=5, label="P50 (median)")
    ax.plot(x, p25, "--", color="#60A5FA", linewidth=1, alpha=0.7, label="P25")
    ax.plot(x, p75, "--", color="#1D4ED8", linewidth=1, alpha=0.7, label="P75")

    ax.set_xticks(x)
    ax.set_xticklabels(levels, rotation=45, ha="right", fontsize=7)
    ax.legend(fontsize=8)

    label = metric.replace("_", " ").title()
    _apply_style(ax, f"{function} — {label} Progression by Level (CFY)")
    ax.set_ylabel(label, fontsize=9)
    fig.tight_layout()

    return capture({
        "type": "chart",
        "title": f"{function} — {label} Progression",
        "image_b64": _b64(fig),
        "alt_text": f"Line chart showing {function} {label} progression across job levels",
    })
