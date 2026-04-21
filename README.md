# HRizard

HRizard is an internal compensation analytics tool that lets HR professionals query salary survey data through natural language — no SQL, no spreadsheets. Ask a question, get back a structured answer with a data table, chart, and key insights, all in one view.

The underlying dataset covers ~11,000 role × location combinations across a 7-tier job hierarchy (module → function → area → focus → category → level → code), with percentile breakdowns (P25, P50, P75, P90) for base salary, total cash, and total compensation across both the current and prior fiscal year.

**What you can ask:**
- *"What is the P75 base salary for Engineering at the Career level?"*
- *"Compare Finance vs. Operations in Total Compensation across Directors."*
- *"Show me year-over-year base salary movement for Marketing Managers."*
- *"Generate pay bands for Data Science at the Senior Expert level with a 50% spread."*
- *"Search for Machine Learning roles and show me their P50 salaries."*

Answers are rendered in a four-panel dashboard: conversation on the left, data table top-right, chart bottom-center, and insights bottom-right. Follow-up question suggestions appear below each response.

---

## Setup

```bash
# 1. Copy env template and fill in your Anthropic API key
cp .env.example .env

# 2. Create and activate the virtual environment
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install backend dependencies
pip install -r backend/requirements.txt

# 4. Install frontend dependencies
cd frontend && npm install && cd ..
```

## Running

```bash
# Backend (from project root, venv active)
cd backend && python app.py

# Frontend (separate terminal)
cd frontend && npm run dev
```

App is available at **http://localhost:5173** · Backend at **http://localhost:5100**

## Architecture

- **Backend**: Flask + Agno agent framework + Claude `claude-sonnet-4-6`
- **Database**: `data.db` opened read-only — compensation survey data, ~11k rows
- **Sessions**: `sessions.db` (auto-created, writable, separate from salary data)
- **Charts**: Matplotlib → base64 PNG (no disk writes, no URL coupling)
- **Frontend**: React 18 + TypeScript + Vite + Tailwind CSS

## Tools

| Tool | Description |
|---|---|
| `get_salary_data` | Salary by function + level + metric + percentile |
| `compare_functions` | Side-by-side comparison of two functions |
| `compare_year_over_year` | CFY vs LFY delta |
| `generate_pay_bands` | Min/mid/max pay bands with configurable spread |
| `analyze_by_category` | Break down a function by job area, focus, or level |
| `get_salary_overview_chart` | Bar chart by level |
| `get_comparison_chart` | Grouped bar chart (two functions) |
| `get_pay_range_chart` | Horizontal band chart (P25–P90) |
| `get_progression_chart` | Line/area progression across levels |
| `search_roles` | Keyword search for job roles |
| `compare_roles` | Side-by-side role comparison by job code |
| `suggest_questions` | RAG-based follow-up question suggestions |

## Notes

- Delete `sessions.db` to reset all conversation history
- `data.db` is never written to — any write attempt raises an exception
- API keys are never logged or returned to the frontend
