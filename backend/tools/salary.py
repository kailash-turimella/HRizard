from db import query
from tools import capture
from tools.utils import find_level, find_function

_METRIC_PREFIX = {
    ("base_salary", "lfy"): "market__1_lfy_base_salary",
    ("base_salary", "cfy"): "market__5_cfy_base_salary",
    ("total_cash", "cfy"): "market__98_cfy_total_cash",
    ("total_compensation", "cfy"): "market__152_cfy_total_compensation",
    ("target_total_compensation", "cfy"): "market__147_cfy_target_total_compensation",
}

_P = {25: "25th_percentile", 50: "50th_percentile", 75: "75th_percentile", 90: "90th_percentile"}


def _col(metric: str, year: str, pct: int) -> str:
    prefix = _METRIC_PREFIX.get((metric, year), _METRIC_PREFIX[("base_salary", "cfy")])
    return f"{prefix}_{_P.get(pct, '50th_percentile')}"


def _fmt(val) -> str | None:
    if val is None or val == "":
        return None
    try:
        return f"${int(float(str(val).replace(',', ''))):,}"
    except (ValueError, TypeError):
        return str(val)


def get_salary_data(function: str, level: str, metric: str = "base_salary", year: str = "cfy", percentile: int = 50) -> dict:
    """Query salary data for a job function and level. metric: base_salary|total_cash|total_compensation|target_total_compensation. year: cfy|lfy. percentile: 25|50|75|90."""
    function = find_function(function)
    level = find_level(level)
    col = _col(metric, year, percentile)
    avg_col = f"{_METRIC_PREFIX.get((metric, year), _METRIC_PREFIX[('base_salary', 'cfy')])}_average"

    rows = query(
        f"SELECT job_area, job_focus, job_level, job_title, job_code, {col} AS p_val, {avg_col} AS avg_val, market__5_cfy_base_salary_employee_count AS emp_count FROM compensation_data WHERE job_function=? AND job_level=? AND job_area NOT LIKE '%Roll-Up%' AND job_focus NOT LIKE '%Roll-Up%' ORDER BY job_area, job_focus",
        (function, level),
    )

    if not rows:
        return capture({"type": "insight", "label": "No Data", "text": f"No salary data found for {function} / {level}."})

    label = f"P{percentile} ({metric.replace('_', ' ').title()})"
    columns = ["Job Area", "Job Focus", "Job Title", "Job Code", label, "Average", "Employees"]
    return capture({
        "type": "table",
        "title": f"{function} — {level} | {metric.replace('_',' ').title()} P{percentile} ({year.upper()})",
        "columns": columns,
        "rows": [{
            "Job Area": r["job_area"], "Job Focus": r["job_focus"],
            "Job Title": r["job_title"], "Job Code": r["job_code"],
            label: _fmt(r["p_val"]), "Average": _fmt(r["avg_val"]), "Employees": r["emp_count"],
        } for r in rows],
        "meta": {"function": function, "level": level, "metric": metric, "year": year, "percentile": percentile},
    })


def compare_functions(function_a: str, function_b: str, level: str, metric: str = "base_salary", percentile: int = 50) -> dict:
    """Side-by-side salary comparison of two job functions at the same level. metric: base_salary|total_cash|total_compensation. percentile: 25|50|75|90."""
    function_a = find_function(function_a)
    function_b = find_function(function_b)
    level = find_level(level)
    col = _col(metric, "cfy", percentile)

    rows = query(
        f"SELECT job_function, AVG(CAST({col} AS REAL)) AS avg_p FROM compensation_data WHERE job_function IN (?,?) AND job_level=? AND {col} IS NOT NULL AND {col}!='' GROUP BY job_function",
        (function_a, function_b, level),
    )

    if len(rows) < 2:
        return capture({"type": "insight", "label": "Insufficient Data", "text": f"Could not find data for both {function_a} and {function_b} at {level}."})

    vals = {r["job_function"]: r["avg_p"] for r in rows}
    a_val = vals.get(function_a, 0)
    b_val = vals.get(function_b, 0)
    diff_pct = ((b_val - a_val) / a_val * 100) if a_val else 0
    label = metric.replace("_", " ").title()

    return capture({
        "type": "table",
        "title": f"{function_a} vs {function_b} — {level} | {label} P{percentile} (CFY)",
        "columns": ["Function", f"P{percentile} {label}", "vs Other"],
        "rows": [
            {"Function": function_a, f"P{percentile} {label}": _fmt(a_val), "vs Other": "baseline"},
            {"Function": function_b, f"P{percentile} {label}": _fmt(b_val), "vs Other": f"{diff_pct:+.1f}%"},
        ],
        "meta": {"function_a": function_a, "function_b": function_b, "level": level, "metric": metric, "percentile": percentile, "diff_pct": round(diff_pct, 1)},
    })


def compare_year_over_year(function: str, level: str, metric: str = "base_salary", percentile: int = 50) -> dict:
    """Compare CFY vs LFY salary for a function and level. metric: base_salary. percentile: 25|50|75|90."""
    function = find_function(function)
    level = find_level(level)
    lfy_col = _col(metric, "lfy", percentile)
    cfy_col = _col(metric, "cfy", percentile)

    rows = query(
        f"SELECT job_area, job_focus, job_title, job_code, {lfy_col} AS lfy_val, {cfy_col} AS cfy_val FROM compensation_data WHERE job_function=? AND job_level=? AND job_area NOT LIKE '%Roll-Up%' AND job_focus NOT LIKE '%Roll-Up%' ORDER BY job_area, job_focus",
        (function, level),
    )

    if not rows:
        return capture({"type": "insight", "label": "No Data", "text": f"No year-over-year data found for {function} / {level}."})

    def yoy(lfy, cfy):
        try:
            l, c = float(str(lfy).replace(",", "")), float(str(cfy).replace(",", ""))
            return f"{((c - l) / l * 100):+.1f}%" if l else "N/A"
        except (ValueError, TypeError):
            return "N/A"

    columns = ["Job Area", "Job Focus", "Job Title", f"LFY P{percentile}", f"CFY P{percentile}", "YoY Change"]
    return capture({
        "type": "table",
        "title": f"{function} — {level} | {metric.replace('_',' ').title()} YoY (LFY→CFY)",
        "columns": columns,
        "rows": [{
            "Job Area": r["job_area"], "Job Focus": r["job_focus"], "Job Title": r["job_title"],
            f"LFY P{percentile}": _fmt(r["lfy_val"]), f"CFY P{percentile}": _fmt(r["cfy_val"]),
            "YoY Change": yoy(r["lfy_val"], r["cfy_val"]),
        } for r in rows],
        "meta": {"function": function, "level": level, "metric": metric, "percentile": percentile},
    })


def analyze_by_category(function: str, group_by: str = "job_area", metric: str = "base_salary", percentile: int = 50) -> dict:
    """Break down salary for a function grouped by job_area|job_focus|job_level. metric: base_salary|total_cash|total_compensation. percentile: 25|50|75|90."""
    function = find_function(function)
    if group_by not in ("job_area", "job_focus", "job_level"):
        group_by = "job_area"
    col = _col(metric, "cfy", percentile)

    rows = query(
        f"SELECT {group_by} AS category, COUNT(*) AS roles, AVG(CAST({col} AS REAL)) AS avg_p, MIN(CAST({col} AS REAL)) AS min_p, MAX(CAST({col} AS REAL)) AS max_p, SUM(CAST(market__5_cfy_base_salary_employee_count AS REAL)) AS total_emp FROM compensation_data WHERE job_function=? AND {col} IS NOT NULL AND {col}!='' AND {group_by} NOT LIKE '%Roll-Up%' GROUP BY {group_by} ORDER BY avg_p DESC",
        (function,),
    )

    if not rows:
        return capture({"type": "insight", "label": "No Data", "text": f"No data for {function} grouped by {group_by}."})

    group_label = group_by.replace("job_", "").replace("_", " ").title()
    columns = [group_label, "Roles", f"Avg P{percentile}", f"Min P{percentile}", f"Max P{percentile}", "Employees"]
    return capture({
        "type": "table",
        "title": f"{function} — {metric.replace('_',' ').title()} P{percentile} by {group_label} (CFY)",
        "columns": columns,
        "rows": [{
            group_label: r["category"], "Roles": r["roles"],
            f"Avg P{percentile}": _fmt(r["avg_p"]), f"Min P{percentile}": _fmt(r["min_p"]),
            f"Max P{percentile}": _fmt(r["max_p"]), "Employees": int(r["total_emp"] or 0),
        } for r in rows],
        "meta": {"function": function, "group_by": group_by, "metric": metric, "percentile": percentile},
    })
