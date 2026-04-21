"""Shared fuzzy-matching helpers for level and function names."""
import re
from db import query

_levels_cache: list[str] | None = None
_functions_cache: list[str] | None = None


def _all_levels() -> list[str]:
    global _levels_cache
    if _levels_cache is None:
        rows = query("SELECT DISTINCT job_level FROM compensation_data WHERE job_level NOT LIKE '%Roll-Up%'")
        _levels_cache = [r["job_level"] for r in rows]
    return _levels_cache


def _all_functions() -> list[str]:
    global _functions_cache
    if _functions_cache is None:
        rows = query("SELECT DISTINCT job_function FROM compensation_data WHERE job_function NOT LIKE '%Roll-Up%'")
        _functions_cache = [r["job_function"] for r in rows]
    return _functions_cache


def _norm(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r'\bsenior\b', 'sr', s)
    s = re.sub(r'\bjunior\b', 'jr', s)
    s = re.sub(r'\bsr\.?\b', 'sr', s)
    s = re.sub(r'\bdir(ector)?\b', 'director', s)
    s = re.sub(r'[^a-z0-9\s]', '', s)
    return s.strip()


def find_level(raw: str) -> str:
    """Return exact DB level string, falling back to fuzzy match. Returns raw if nothing found."""
    levels = _all_levels()
    # exact match (case insensitive)
    for lvl in levels:
        if lvl.lower() == raw.lower():
            return lvl
    # normalised exact match
    n = _norm(raw)
    for lvl in levels:
        if _norm(lvl) == n:
            return lvl
    # normalised prefix match (e.g. "sr supervisor" in "sr supervisor m2")
    for lvl in levels:
        nl = _norm(lvl)
        if nl.startswith(n) or n in nl:
            return lvl
    # match by level code in parens, e.g. "(M2)" or "M2" in raw
    code = re.search(r'\b([EFMPSRefmpsr]\d+[A-Za-z]?)\b', raw)
    if code:
        c = code.group(1).upper()
        for lvl in levels:
            if f"({c})" in lvl:
                return lvl
    return raw


def find_function(raw: str) -> str:
    """Return exact DB function string, falling back to fuzzy match. Returns raw if nothing found."""
    functions = _all_functions()
    for fn in functions:
        if fn.lower() == raw.lower():
            return fn
    n = _norm(raw)
    for fn in functions:
        if _norm(fn) == n:
            return fn
    for fn in functions:
        if n in _norm(fn) or _norm(fn).startswith(n):
            return fn
    return raw
