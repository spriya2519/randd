# Inventory Dashboard (React + FastAPI)

## Backend
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

## Frontend
cd frontend
npm install
npm run dev        # opens http://localhost:5173 (proxies /api to port 8000)

## Input columns (any order, names matched flexibly)
Code, Description, Category, Opening Qty, Opening Value, Receipt Qty, Receipt Value,
Issue Qty, Issue Value, Closing Qty, Closing Value (closing is calculated if missing).

## Logic
ABC: cumulative 70/20/10 of consumption (or closing) value.
FSN: Fast if turnover (issue value / average stock value) >= threshold, Slow if lower, Non-moving if no issues.
Cover days: closing qty / (issue qty / period days).

## Production notes
Restrict CORS origins in main.py, add authentication, and move to a database (PostgreSQL) if you need history.
