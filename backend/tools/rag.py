import json
import os
import random
from tools import capture

_RAG_DATA: list[dict] | None = None


def _load() -> list[dict]:
    global _RAG_DATA
    if _RAG_DATA is None:
        _root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        default = os.path.join(_root, "questions_rag.json")
        path = os.path.abspath(os.getenv("RAG_PATH", default))
        with open(path) as f:
            _RAG_DATA = json.load(f)
    return _RAG_DATA


def suggest_questions(current_question: str, category: str | None = None, count: int = 4) -> dict:
    """
    Suggest follow-up questions based on the current query context using the RAG template library.

    Args:
        current_question: The question the user just asked (used to find relevant suggestions)
        category: Optional filter — "Comparison", "Salary Range", or "Progression"
        count: Number of suggestions to return (default 4)
    """
    data = _load()

    pool = data
    if category:
        filtered = [d for d in data if d.get("category") == category]
        if filtered:
            pool = filtered

    # Simple relevance: prefer entries whose initial_question shares words with current_question
    current_words = set(current_question.lower().split())
    def score(entry: dict) -> int:
        q_words = set(entry.get("initial_question", "").lower().split())
        return len(current_words & q_words)

    scored = sorted(pool, key=score, reverse=True)
    # Take top half by score, shuffle, then pick `count`
    top = scored[:max(count * 3, 12)]
    random.shuffle(top)
    selected = top[:count]

    questions = [e["initial_question"] for e in selected]
    # Also include any follow-ups from selected entries
    follow_ups = []
    for e in selected:
        follow_ups.extend(e.get("follow_ups", []))
    if follow_ups:
        questions += random.sample(follow_ups, min(2, len(follow_ups)))

    return capture({
        "type": "suggestions",
        "questions": questions[:count + 2],
    })
