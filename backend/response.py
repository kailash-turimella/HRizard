from dataclasses import dataclass
from typing import Literal


@dataclass
class ContentBlock:
    type: Literal["text", "table", "chart", "insight"]
    content: dict


def build_response(agent_text: str, tool_results: list[dict]) -> dict:
    """
    Assembles the final API response from:
    - agent_text: the LLM's natural-language explanation
    - tool_results: list of typed dicts captured directly from tool return values
    """
    blocks = [{"type": "text", "text": agent_text}]
    suggestions: list[str] = []

    for result in tool_results:
        t = result.get("type")
        if t == "table":
            blocks.append(result)
        elif t == "chart":
            blocks.append(result)
        elif t == "insight":
            blocks.append(result)
        elif t == "suggestions":
            suggestions.extend(result.get("questions", []))

    return {"blocks": blocks, "suggestions": suggestions}
