from db import query
from tools import capture


def _fmt(val) -> str | None:
    if val is None or val == "":
        return None
    try:
        return f"${int(float(str(val).replace(',', ''))):,}"
    except (ValueError, TypeError):
        return str(val)


def search_roles(keyword: str, limit: int = 20) -> dict:
    """Search job roles by keyword across title, focus, and area. Returns matching roles with P50 base salary."""
    pattern = f"%{keyword}%"
    rows = query(
        "SELECT DISTINCT job_function, job_area, job_focus, job_level, job_title, job_code, market__5_cfy_base_salary_50th_percentile AS p50_base FROM compensation_data WHERE (job_title LIKE ? OR job_focus LIKE ? OR job_area LIKE ?) AND job_area NOT LIKE '%Roll-Up%' AND job_focus NOT LIKE '%Roll-Up%' ORDER BY job_function, job_level LIMIT ?",
        (pattern, pattern, pattern, limit),
    )

    if not rows:
        return capture({"type": "insight", "label": "No Results", "text": f"No roles found matching '{keyword}'."})

    columns = ["Function", "Job Area", "Job Focus", "Level", "Job Title", "Job Code", "P50 Base (CFY)"]
    return capture({
        "type": "table",
        "title": f"Role Search: '{keyword}' ({len(rows)} results)",
        "columns": columns,
        "rows": [{"Function": r["job_function"], "Job Area": r["job_area"], "Job Focus": r["job_focus"], "Level": r["job_level"], "Job Title": r["job_title"], "Job Code": r["job_code"], "P50 Base (CFY)": _fmt(r["p50_base"])} for r in rows],
        "meta": {"keyword": keyword, "count": len(rows)},
    })


def compare_roles(job_code_a: str, job_code_b: str) -> dict:
    """Side-by-side compensation comparison between two roles by job code."""
    rows = query(
        "SELECT job_code, job_title, job_function, job_level, market__5_cfy_base_salary_25th_percentile AS p25_base, market__5_cfy_base_salary_50th_percentile AS p50_base, market__5_cfy_base_salary_75th_percentile AS p75_base, market__5_cfy_base_salary_90th_percentile AS p90_base, market__98_cfy_total_cash_50th_percentile AS p50_cash, market__152_cfy_total_compensation_50th_percentile AS p50_tc FROM compensation_data WHERE job_code IN (?,?)",
        (job_code_a, job_code_b),
    )

    if not rows:
        return capture({"type": "insight", "label": "No Data", "text": f"Could not find data for job codes {job_code_a} and/or {job_code_b}."})

    by_code = {r["job_code"]: r for r in rows}
    salary_fields = {"p25_base", "p50_base", "p75_base", "p90_base", "p50_cash", "p50_tc"}
    metrics = [
        ("Job Title", "job_title"), ("Function", "job_function"), ("Level", "job_level"),
        ("P25 Base Salary", "p25_base"), ("P50 Base Salary", "p50_base"),
        ("P75 Base Salary", "p75_base"), ("P90 Base Salary", "p90_base"),
        ("P50 Total Cash", "p50_cash"), ("P50 Total Comp", "p50_tc"),
    ]

    table_rows = []
    for label, field in metrics:
        a_raw = by_code.get(job_code_a, {}).get(field)
        b_raw = by_code.get(job_code_b, {}).get(field)
        a_val = _fmt(a_raw) if field in salary_fields else (a_raw or "—")
        b_val = _fmt(b_raw) if field in salary_fields else (b_raw or "—")
        table_rows.append({"Metric": label, job_code_a: a_val, job_code_b: b_val})

    return capture({
        "type": "table",
        "title": f"Role Comparison: {job_code_a} vs {job_code_b}",
        "columns": ["Metric", job_code_a, job_code_b],
        "rows": table_rows,
        "meta": {"job_code_a": job_code_a, "job_code_b": job_code_b},
    })
