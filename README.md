# LakshyaLoop

LakshyaLoop is a goal-first financial planning and adaptive monitoring prototype for young and first-time earners. It combines a transparent, deterministic planning core with an interactive dashboard to help users understand how a long-term goal, monthly savings, inflation, market movement, income, and emergency reserves interact over time.

The project turns a financial goal into a continuously understandable plan: it estimates a future target, projects the likely corpus, identifies funding gaps, explores recovery options, and requires explicit user approval before plan changes are recorded.

> LakshyaLoop is a demonstration and decision-support project, not a bank, investment adviser, or regulated financial service. Returns are illustrative and guaranteed outcomes should never be assumed.

## What the project does

### Goal planning
- Converts a goal description and target horizon into structured planning inputs.
- Compares current savings and planned monthly contributions with an inflation-adjusted target.
- Produces a month-by-month projection of the projected corpus and funding position.
- Clearly identifies whether the goal is feasible, constrained, or financially infeasible under the chosen assumptions.

### Emergency reserve analysis
- Calculates adaptive reserve requirements from essential monthly expenses and a target coverage period.
- Distinguishes usable surplus from money that should remain protected as a safety net.
- Uses reserve health as an input to allocation and recovery recommendations.

### Cash-flow resilience
- Assesses whether the proposed savings contribution is compatible with income and essential expenses.
- Keeps reserve protection and everyday obligations visible when suggesting plan changes.

### Market and scenario monitoring
- Simulates market declines, rallies, goal-cost escalation, income interruptions, contribution changes, windfalls, and emergency expenses.
- Recalculates projected outcomes without changing the live plan.
- Generates alternative recovery actions such as adjusting the monthly contribution, extending the horizon, lowering the target, or releasing protected surplus.

### Transparent approvals
- Presents recommendations and their trade-offs before a change is applied.
- Requires disclosure acknowledgment for approving a plan change.
- Records accepted, rejected, and deferred decisions for user-visible audit context.

### Interactive dashboard
- Provides an at-a-glance goal status and funding summary.
- Displays a growth trajectory and a projected investment mix.
- Includes live input controls, market-pulse indicators, scenario insights, and decision confirmation.

## How it works

LakshyaLoop is organized around two layers:

1. **Deterministic planning engines** calculate projections, reserve requirements, allocation constraints, cash-flow resilience, and stress scenarios.
2. **Experience and monitoring layers** present explanations, detect stale or material events, classify severity, and maintain a user approval trail.

The goal of this separation is to keep financial calculations explainable and reproducible while allowing presentation and advisory behavior to evolve independently.

## Technology overview

- **Backend:** FastAPI
- **Frontend:** Streamlit
- **Charts:** Plotly
- **Data validation:** Pydantic
- **Configuration:** Environment variables through `python-dotenv`
- **Testing:** Pytest

The application also includes an offline, deterministic goal-text parser for extracting a cost and timeframe from natural-language input. It does not require a live language-model service for its core calculations.

## Project structure

```text
Lakshya-Loop/
├── backend/
│   ├── ai/             # Goal parsing and plain-language explanations
│   ├── approvals/      # Approval and decision audit behavior
│   ├── engines/        # Goal, reserve, allocation, cash-flow, and stress engines
│   ├── models/         # API request and response models
│   ├── monitoring/     # Freshness, severity, and notification behavior
│   ├── tests/          # Deterministic engine tests
│   └── main.py         # FastAPI application and routes
├── data/
│   └── sample_scenarios.json
├── frontend/
│   └── app.py          # Streamlit dashboard
├── .env.example        # Safe configuration template
├── requirements.txt
└── README.md
```

## Run locally

### Prerequisites
- Python 3.10 or newer
- `pip` and virtual-environment support

### 1. Clone the repository

```bash
git clone https://github.com/Vishu200672/Lakshya-Loop.git
cd Lakshya-Loop
```

### 2. Create and activate an environment

```bash
python -m venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure local settings

Create a local environment file from the safe template:

```bash
cp .env.example .env
```

On Windows, copy `.env.example` to `.env` manually.

Keep credentials and private values only in `.env`. Never commit `.env` or place secrets directly in source files, sample data, or documentation. The repository ignores common local secret and database files.

If an optional external AI provider is enabled in a future deployment, store its credentials using the hosting platform's secret manager and reference them through environment variables. Do not publish provider keys in logs, screenshots, or README examples.

### 5. Start the backend API

```bash
uvicorn backend.main:app --reload
```

The API will normally be available at `http://127.0.0.1:8000`, with interactive OpenAPI documentation at `http://127.0.0.1:8000/docs`.

### 6. Start the dashboard

Open another terminal in the project directory with the virtual environment activated:

```bash
streamlit run frontend/app.py
```

The dashboard will normally open at `http://localhost:8501`.

## API overview

The backend exposes routes for:

- Creating and retrieving planning goals
- Calculating goal projections
- Calculating adaptive reserve requirements
- Evaluating allocation constraints
- Running financial stress scenarios
- Evaluating monitored events
- Retrieving notification records
- Recording explicit approval decisions

Use the interactive `/docs` page for the complete, generated request and response schema. The running API is the source of truth for available routes and field names.

## Testing

Run the deterministic test suite with:

```bash
pytest backend/tests/
```

Tests cover projection calculations, reserve calculations, and stress-scenario behavior. Add tests for every change that alters financial formulas, thresholds, or scenario outcomes.

## Data, storage, and privacy

- The included scenarios are illustrative and contain no requirement to use real customer data.
- The prototype currently uses in-memory goal and notification state for a local session.
- Approval activity is surfaced in the dashboard as an audit trail.
- Do not enter real account numbers, passwords, payment details, identity documents, or API secrets in the interface or sample files.
- Before production use, the project would need durable storage, authentication, authorization, encryption, consent management, audit controls, and a threat model appropriate to its deployment environment.

## Assumptions and limitations

LakshyaLoop is intentionally formula-driven and explainable. Its results depend on the assumptions supplied by the user, including:

- Target cost and target date
- Existing savings
- Monthly contribution
- Inflation expectation
- Illustrative investment return
- Essential expenses
- Emergency reserve target
- Risk comfort and income stability

The calculations do not:

- Guarantee investment performance
- Replace personalized legal or financial advice
- Validate real-world market, fund, tax, or insurance data
- Represent a regulated fiduciary recommendation
- Complete a suitability assessment or investor-risk profile

The reserve, allocation, and projection values should be reviewed critically and used only as educational or prototyping inputs.

## Security and contribution guidelines

- Keep all API keys, database credentials, and provider tokens private.
- Review `.env.example` before sharing configuration changes.
- Do not commit generated databases, virtual environments, cache directories, or local secret files.
- Use least-privilege access for any third-party service integrations.
- Validate every external input at the API boundary.
- Keep financial formulas isolated, tested, and reproducible.

If you find a sensitive value accidentally committed, rotate it immediately and remove it from the repository history where applicable.

## License

MIT License

Copyright (c) 2026 Vishu200672

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
