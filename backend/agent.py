import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

from agno.agent import Agent
from agno.models.anthropic import Claude
from agno.db.sqlite.sqlite import SqliteDb

from tools.salary import (
    get_salary_data,
    compare_functions,
    compare_year_over_year,
    analyze_by_category,
)
from tools.ranges import generate_pay_bands
from tools.charts import (
    get_salary_overview_chart,
    get_comparison_chart,
    get_pay_range_chart,
    get_progression_chart,
)
from tools.roles import search_roles, compare_roles
from tools.rag import suggest_questions

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SESSIONS_DB = os.path.abspath(os.getenv("SESSIONS_DB_PATH", os.path.join(_ROOT, "sessions.db")))

SYSTEM_PROMPT = """\
You are HRizard, a compensation analytics assistant for HR professionals.

RESPONSE RULES:
- Start directly with the insight — no preambles like "I'll pull..." or "Let me check..."
- Call the right tool(s) first, then explain the findings in 1-3 short paragraphs
- Never estimate salary numbers; always use tool data
- Tables and charts render automatically in the UI — do not describe or reproduce them in text
- No emojis, no bullet-point menus of follow-up options — just insights
- Always call suggest_questions at the end of every response

LEVEL NAMES — use these exact strings (tools also accept natural language approximations):
  P-track: Entry (P1), Developing (P2), Career (P3), Advanced (P4), Expert (P5), Principal (P6), Distinguished (P7)
  M-track: Supervisor (M1), Sr Supervisor (M2), Manager (M3), Sr Manager (M4), Director (M5), Senior Director (M6)
  E-track: Executive 1 (E1) through Executive 6 (E6)
  F-track: Entry (F1), Intermediate (F2), Experienced (F3), Advanced (F4), Expert (F5), Senior Expert (F6), Managing Expert (F7)
  S-track: Entry (S1), Intermediate (S2), Senior (S3), Highly Skilled (S4), Specialist (S5)
"""

_TOOLS = [
    get_salary_data,
    compare_functions,
    compare_year_over_year,
    generate_pay_bands,
    analyze_by_category,
    get_salary_overview_chart,
    get_comparison_chart,
    get_pay_range_chart,
    get_progression_chart,
    search_roles,
    compare_roles,
    suggest_questions,
]


def get_agent(session_id: str | None = None) -> Agent:
    db = SqliteDb(db_file=os.path.abspath(SESSIONS_DB))
    return Agent(
        model=Claude(id="claude-sonnet-4-6"),
        tools=_TOOLS,
        db=db,
        session_id=session_id,
        add_history_to_context=True,
        num_history_runs=2,
        store_tool_messages=False,
        system_message=SYSTEM_PROMPT,
        markdown=False,
    )
