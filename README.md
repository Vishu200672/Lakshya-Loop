# LakshyaLoop
### AI-Powered Goal-First Financial Planning & Adaptive Monitoring

LakshyaLoop is a hybrid AI + deterministic financial planning prototype designed for young and first-time earners.

## Setup & Launch
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Run FastAPI backend:
```bash
uvicorn backend.main:app --reload
```

Run Streamlit frontend:
```bash
streamlit run frontend/app.py
```

Run deterministic test suite:
```bash
pytest backend/tests/
```

## Disclaimer
All sample customers, financial values, rates, projections, and scenarios are strictly illustrative.
