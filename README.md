# Financial Intelligence System

An agentic AI-powered platform for financial research, business analytics, financial statement analysis and automated reporting.

## Overview

Financial Intelligence System is a standalone financial analytics and research web application designed around one engineering principle: **deterministic computation for numbers, AI orchestration for narrative synthesis**.

Businesses and analysts frequently face two recurring gaps when working with financial statements and equity research: spreadsheet workflows are error-prone and lack automated validation, while standalone LLM tools risk inventing or miscalculating financial figures. This platform separates those responsibilities cleanly—running accounting validation, financial ratio calculations, revenue and expense analysis, and composite scoring in pure Python before passing verified figures to coordinated AI agents for structured reporting.

This application is a customized extension of the open-source FinRobot codebase, prepared as an independent portfolio application with its own visual identity, enterprise dashboard UX, and deterministic business financial health module.

## Features

- **Business Financial Health Dashboard**: Interactive multi-period dashboard displaying composite health scores (0–100, grades A–F), weighted component breakdowns (profitability, liquidity, leverage, growth, cash flow), KPI cards, and Chart.js visualizations.
- **Revenue and Expense Analysis**: Automated period-over-period breakdowns covering revenue, COGS, operating expenses, gross profit, operating income, net income, YoY growth rates, and CAGR.
- **Financial Ratio Engine**: Pure-Python computation of liquidity (Current, Quick, Cash), profitability (Gross, Operating, Net margins, ROA, ROE), leverage (Debt-to-Equity, Debt-to-Assets, Interest Coverage), efficiency (Asset Turnover, OpEx ratio), and cash flow ratios (Operating CF margin, Free Cash Flow, FCF margin).
- **Financial Data Validation**: Automated checks for duplicate periods, non-finite values, negative core lines, unexpected negative balances, accounting identity (`Assets = Liabilities + Equity`) discrepancies, and sub-balance consistency, producing a structured data quality score.
- **Verified Financial Insights**: Deterministic, audit-grounded findings referencing exact computed values. Optionally enriches executive summaries via OpenAI-compatible LLMs when API credentials are configured, with explicit mode labeling (`Deterministic` vs `LLM-Assisted`).
- **Multi-Agent Equity Research Pipeline**: Preserves the underlying 8-agent research workflow for company overview, investment thesis, valuation analysis, competitor landscape, risk factors, catalysts, news summaries, and automated HTML/PDF report generation.
- **Authentication and Access Control**: Session-based authentication with normalized email handling, password hashing, administrator routes, per-user report ownership enforcement, and redacted request logging.

## System Architecture

```mermaid
flowchart TB
    subgraph Client["Web Interface (Vue 3 + Tailwind CSS + Chart.js)"]
        UI1["Business Financial Health Dashboard"]
        UI2["Equity Research Pipeline UI"]
        UI3["Reports Archive & Auth Views"]
    end

    subgraph API["FastAPI Application Layer (finrobot_equity/web_app)"]
        AUTH["Auth & Access Control<br/>(auth.py, admin_routes.py)"]
        ROUTES["REST API Routes<br/>(main.py)"]
        MW["Request Logger<br/>(secret redaction)"]
        DB["SQLAlchemy + SQLite / PostgreSQL"]
    end

    subgraph Core["Deterministic Financial Engine (finrobot_equity/core)"]
        FH["Financial Health Engine<br/>(financial_health.py)"]
        VAL["Statement Validator"]
        RAT["Ratio & Scoring Engine"]
        EQ["Equity Analysis & Valuation<br/>(financial_data_processor.py, valuation_engine.py)"]
    end

    subgraph Agents["AI Agent & Reporting Layer"]
        MGR["Agent Manager & 8 Section Agents"]
        RPT["HTML / PDF Report Renderers<br/>(ReportLab, Jinja/HTML)"]
    end

    subgraph Ext["External Services (Optional / Live Mode)"]
        FMP["Financial Modeling Prep API"]
        LLM["OpenAI-Compatible LLM API"]
        OPT["Alpha Vantage / Adanos / Web News"]
    end

    Client --> MW --> ROUTES
    ROUTES --> AUTH --> DB
    ROUTES --> FH
    FH --> VAL
    FH --> RAT
    ROUTES --> EQ
    EQ --> FMP
    EQ --> OPT
    EQ --> MGR --> LLM
    MGR --> RPT
    FH -. "Optional summary enrichment" .-> LLM
```

## AI Agent Workflow

1. **Data Collection**: Financial statements and market data are retrieved from Financial Modeling Prep (with optional Alpha Vantage and web news fallbacks), or submitted directly as structured JSON/sample datasets in the Financial Health Dashboard.
2. **Deterministic Validation**: Input statements undergo automated integrity checks—period uniqueness, finite numeric values, non-negative core lines, and accounting-identity checks (`Assets = Liabilities + Equity`).
3. **Quantitative Computation**: Pure-Python modules calculate revenue/expense trajectories, CAGRs, liquidity/profitability/leverage/efficiency/cash-flow ratios, forecasts, peer multiples, and composite health scores without invoking any LLM.
4. **Agent Synthesis**: For live equity research reports, `agent_manager.py` coordinates specialized section agents (`tagline`, `company_overview`, `investment_overview`, `valuation_overview`, `risks`, `competitor_analysis`, `major_takeaways`, `news_summary`), passing computed figures as grounded context.
5. **Report Compilation**: Verified metrics, charts, and synthesized narratives are rendered into standalone HTML and ReportLab PDF reports or displayed interactively inside the dashboard.

## Technology Stack

- **Backend**: Python 3.11+ (tested on Python 3.13.3), FastAPI, Uvicorn, Pydantic v2, SQLAlchemy
- **Financial & Data Computing**: NumPy, Pandas, Matplotlib, ReportLab
- **AI Orchestration**: OpenAI Python SDK / OpenAI Agents SDK (live report generation), PydanticAI (desktop module)
- **Frontend (Web App)**: Vue 3, Tailwind CSS, Chart.js, Jinja2 templates, custom enterprise CSS design system
- **Storage**: SQLite (default local) with PostgreSQL support via `DATABASE_URL`
- **Testing**: Pytest, Python `unittest`, FastAPI `TestClient` / HTTPX

## Project Structure

```text
financial-intelligence-system/
├── figs/                                      # Application logo and screenshots
├── finrobot_equity/                           # Primary web app & equity research engine
│   ├── core/
│   │   ├── config/config.ini.example          # API configuration template
│   │   ├── output/                            # Generated & sample HTML reports
│   │   ├── src/
│   │   │   ├── generate_financial_analysis.py # CLI Step 1: data & analysis
│   │   │   ├── create_equity_report.py        # CLI Step 2: HTML report rendering
│   │   │   ├── generate_pdf_report.py         # CLI Step 3: PDF export
│   │   │   └── modules/
│   │   │       ├── financial_health.py        # Deterministic health, validation & ratio engine
│   │   │       ├── financial_data_processor.py
│   │   │       ├── valuation_engine.py
│   │   │       ├── sensitivity_analyzer.py
│   │   │       ├── catalyst_analyzer.py
│   │   │       ├── html_template_professional.py
│   │   │       ├── professional_pdf_report.py
│   │   │       └── equity_agents/             # 8 specialized report-writing agents
│   │   └── tests/
│   │       ├── test_financial_health.py       # Unit tests for validation, ratios & scoring
│   │       ├── test_statement_fallback.py
│   │       └── test_news_fallback.py
│   ├── web_app/
│   │   ├── main.py                            # FastAPI server & REST endpoints
│   │   ├── auth.py                            # Authentication & admin role checks
│   │   ├── admin_routes.py                    # Admin monitoring endpoints
│   │   ├── database/                          # SQLAlchemy models, CRUD & connection
│   │   ├── middleware/request_logger.py       # Logging with secret redaction
│   │   ├── static/                            # Logo SVG, favicon SVG & style.css
│   │   ├── templates/                         # login.html, index.html, parallel_dashboard.html
│   │   └── tests/                             # Access control, auth & redaction tests
│   ├── requirements.txt
│   └── run_web_app.py
├── finrobot_desktop/                          # Preserved V2 desktop/CLI engine (PydanticAI + React)
├── finrobot_autogen/                          # Preserved V0 AutoGen library (`finrobot` import)
├── .env.example                               # Environment variable template
├── Dockerfile                                 # Container definition for web app
├── LICENSE                                    # Apache License 2.0
├── NOTICE                                     # Required upstream attribution notice
├── TRADEMARK_POLICY.md                        # Upstream trademark policy
└── setup.py                                   # Package metadata (preserves `finrobot` import)
```

## Installation

1. **Clone the repository**

```bash
git clone https://github.com/prajapatisuraj0229/financial-intelligence-system.git
cd financial-intelligence-system
```

2. **Create and activate a virtual environment**

```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r finrobot_equity/requirements.txt
```

## Configuration

Copy `.env.example` to `.env` (or configure `finrobot_equity/core/config/config.ini` from `config.ini.example`):

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `WEB_HOST` | `127.0.0.1` | Server bind address |
| `WEB_PORT` | `8001` | Server port |
| `DATABASE_URL` | local SQLite | SQLAlchemy database URL |
| `FIS_ADMIN_EMAIL` | `admin@financial-intelligence.local` | Initial administrator email |
| `FIS_ADMIN_EMAILS` | `admin@financial-intelligence.local` | Comma-separated admin emails |
| `FIS_ADMIN_PASSWORD` | randomly generated | Initial admin password (printed on first start if unset) |
| `FMP_API_KEY` | — | Financial Modeling Prep API key (live equity reports) |
| `OPENAI_API_KEY` | — | OpenAI-compatible API key (narrative generation & optional AI summary) |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | Optional custom OpenAI-compatible endpoint |
| `OPENAI_MODEL` | `gpt-4o-mini` | Model used for optional narrative generation |

> Legacy `FINROBOT_ADMIN_*` environment variables remain supported for backward compatibility. The Business Financial Health Dashboard operates fully in **deterministic mode** without any external API keys.

## Usage

### Run the Web Application

```bash
python -m uvicorn finrobot_equity.web_app.main:app --host 127.0.0.1 --port 8001
```

Open `http://127.0.0.1:8001` in a browser, sign in (or register an account), and explore:

- **Financial Health**: Inspect pre-loaded sample datasets (Enterprise SaaS, Retail & Commerce, Industrial Manufacturing—explicitly labeled `Sample Dataset`), or click **Import Custom JSON** to validate and analyze your own multi-period financial statements.
- **Equity Research**: Enter a ticker symbol, company name, and optional comparable peers to generate HTML/PDF research reports (requires `FMP_API_KEY` and `OPENAI_API_KEY`).
- **Reports Archive**: View generated HTML/PDF reports and inspect execution logs.

### Key API Endpoints

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/system/status` | No | Non-sensitive platform status and module readiness |
| `GET` | `/api/health/samples` | Yes | Retrieve curated multi-period sample datasets |
| `POST` | `/api/health/analyze` | Yes | Validate statements and compute KPIs, ratios, score, and insights |
| `POST` | `/api/run` | Yes | Launch the equity research report pipeline |
| `GET` | `/api/history` | Yes | List the authenticated user's report history |

## Screenshots

| Sign-In Workspace | Financial Health Dashboard |
| :---: | :---: |
| ![Financial Intelligence System Sign In](figs/fis-login.png) | ![Business Financial Health Dashboard](figs/fis-dashboard.png) |

| Ratios, Validation & Verified Insights | Equity Research Pipeline |
| :---: | :---: |
| ![Financial Ratios and Validation](figs/fis-dashboard-analytics.png) | ![Equity Research Pipeline](figs/fis-equity-research.png) |

## Testing

Run the deterministic financial health engine tests and web application security/auth tests:

```bash
python -m pytest finrobot_equity/core/tests/test_financial_health.py \
                 finrobot_equity/web_app/tests/test_access_control.py \
                 finrobot_equity/web_app/tests/test_auth_and_request_logs.py -v
```

Latest verified test run (Python 3.13.3, Windows):

- **33 passed** across `test_financial_health.py` (10), `test_access_control.py` (14), and `test_auth_and_request_logs.py` (9).
- All `POST /api/health/analyze`, `GET /api/health/samples`, `GET /api/system/status`, authentication gating (`401`/`422`/`200`), and branding checks verified via FastAPI `TestClient`.
- Note: On Windows, `test_access_control.py` emits a pre-existing SQLite temp-directory teardown warning (`PermissionError` on cleanup) after all assertions pass. Optional integration suites requiring `yfinance`/`pytz` or live external API keys are run separately after installing full requirements.

## Limitations

- Live equity research report generation requires external API credentials (`FMP_API_KEY`, `OPENAI_API_KEY`) and network access.
- Pre-loaded datasets in the Financial Health Dashboard are clearly marked **Sample Dataset** and provided for demonstration and validation testing.
- AI-generated summaries and research narratives are informational and must not be treated as professional financial, tax, or investment advice.
- The frontend loads Tailwind CSS, Vue 3, and Chart.js via CDN in its default configuration; offline deployments should vendor those assets locally.
- Internal Python package names (`finrobot`, `finrobot_equity`) are intentionally retained to preserve import compatibility across existing modules and tests.

## License and Acknowledgments

This project is licensed under the **Apache License, Version 2.0** — see [LICENSE](LICENSE), [NOTICE](NOTICE), and [TRADEMARK_POLICY.md](TRADEMARK_POLICY.md).

**Attribution:** Financial Intelligence System is a customized derivative extension built on the open-source [FinRobot](https://github.com/AI4Finance-Foundation/FinRobot) framework originally developed by the AI4Finance Foundation (Apache 2.0). All required upstream license, copyright, and trademark notices have been preserved.

## Maintainer

**Suraj Prajapati**
