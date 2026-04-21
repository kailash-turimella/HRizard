import threading

_local = threading.local()


def get_captured_outputs() -> list[dict]:
    if not hasattr(_local, "outputs"):
        _local.outputs = []
    return _local.outputs


def reset_captured_outputs() -> None:
    _local.outputs = []


def capture(result: dict) -> str:
    """
    Store the full structured result for the response builder, then return a
    short plain-text summary back to the LLM. This keeps tool_result messages
    small (< 50 tokens) so charts and large tables don't blow the token budget.
    """
    t = result.get("type") if isinstance(result, dict) else None
    if t in ("table", "chart", "insight", "suggestions"):
        get_captured_outputs().append(result)

    if t == "table":
        rows = result.get("rows", [])
        return f"[Table generated: {result.get('title', '')} — {len(rows)} rows]"
    if t == "chart":
        return f"[Chart generated: {result.get('title', '')}]"
    if t == "insight":
        label = result.get("label", "")
        text = result.get("text", "")
        return f"[{label}: {text}]" if label else f"[{text}]"
    if t == "suggestions":
        return f"[{len(result.get('questions', []))} follow-up suggestions generated]"
    return str(result)
