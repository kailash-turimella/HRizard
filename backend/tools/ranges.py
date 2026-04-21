from db import query
from tools import capture
from tools.utils import find_level, find_function

_METRIC_PREFIX = {
    ("base_salary", "cfy"): "market__5_cfy_base_salary",
    ("total_cash", "cfy"): "market__98_cfy_total_cash",
    ("total_compensation", "cfy"): "market__152_cfy_total_compensation",
}
_P = {25: "25th_percentile", 50: "50th_percentile", 75: "75th_percentile", 90: "90th_percentile"}


def _fmt(val: float) -> str:
    return f"${int(val):,}"


def generate_pay_bands(function: str, level: str, metric: str = "base_salary", spread_pct: float = 50.0, anchor_percentile: int = 50) -> dict:
    """Generate min/midpoint/max pay bands. metric: base_salary|total_cash|total_compensation. spread_pct: total band width %. anchor_percentile: 25|50|75|90."""
    function = find_function(function)
    level = find_level(level)
    prefix = _METRIC_PREFIX.get((metric, "cfy"), _METRIC_PREFIX[("base_salary", "cfy")])
    col = f"{prefix}_{_P.get(anchor_percentile, '50th_percentile')}"

    rows = query(
        f"SELECT job_area, job_focus, job_title, job_code, CAST({col} AS REAL) AS mid_market FROM compensation_data WHERE job_function=? AND job_level=? AND {col} IS NOT NULL AND {col}!='' AND job_area NOT LIKE '%Roll-Up%' AND job_focus NOT LIKE '%Roll-Up%' ORDER BY job_area, job_focus",
        (function, level),
    )

    if not rows:
        return capture({"type": "insight", "label": "No Data", "text": f"No market data found for {function} / {level}."})

    half = spread_pct / 200.0
    table_rows = []
    for r in rows:
        mid = r["mid_market"]
        if not mid:
            continue
        table_rows.append({
            "Job Area": r["job_area"], "Job Focus": r["job_focus"],
            "Job Title": r["job_title"], "Job Code": r["job_code"],
            "Min": _fmt(mid * (1 - half)), "Midpoint": _fmt(mid), "Max": _fmt(mid * (1 + half)),
            "Spread %": f"{spread_pct:.0f}%",
        })

    return capture({
        "type": "table",
        "title": f"{function} — {level} | {metric.replace('_',' ').title()} Pay Bands (P{anchor_percentile} anchor, {spread_pct:.0f}% spread)",
        "columns": ["Job Area", "Job Focus", "Job Title", "Job Code", "Min", "Midpoint", "Max", "Spread %"],
        "rows": table_rows,
        "meta": {"function": function, "level": level, "metric": metric, "spread_pct": spread_pct, "anchor_percentile": anchor_percentile},
    })
