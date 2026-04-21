# HRizard

Internal HR compensation analytics chatbot. Ask natural-language questions about salary data; get back structured tables, charts, and insights.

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
