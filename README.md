# Idlepoint

Find the work worth automating: describe a small business and its repetitive tasks, and Idlepoint produces a ranked, costed automation assessment with every assumption shown.

![Python](https://img.shields.io/badge/python-3.12-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Language](https://img.shields.io/badge/language-Python-yellow)
[![CI](https://github.com/Aaronj87/idlepoint/actions/workflows/ci.yml/badge.svg)](https://github.com/Aaronj87/idlepoint/actions/workflows/ci.yml)

![Idlepoint assessment results for the Valley Freight Brokers sample](docs/screenshots/02-results.png)

## Overview

Small businesses know they waste time on repetitive work, but "we should automate something" is not a plan. Which task first? What is it worth? What will it cost, and what could go wrong? Idlepoint turns a short intake (what the business does, its day-to-day operations, pain points, team size, and loaded labor cost) into a ranked list of automation opportunities, each with an Automation Opportunity Score, estimated hours and dollars saved, setup and running costs, the payback period, the risks, and the human approvals that should stay in place.

Every number is an estimate built from assumptions that are printed next to it: the share of the task the automation can realistically take over, the labor rate you entered, the setup cost range. The summary says plainly that nothing is a verified result. That framing is the product: an honest starting point for a decision, not a sales pitch with inflated savings.

The built-in engine is a deterministic knowledge base of common business processes (email triage, invoice intake, data entry, report generation, lead follow-up, and more) matched against the intake. With an OpenAI-compatible endpoint configured, a model can extend the analysis; the deterministic results remain the baseline and the mode in use is always shown.

## Key features

- **Guided intake**: business description, operations, pain points, software in use, team size, labor cost, plus a per-task breakdown (frequency, minutes per run, people involved) for finer estimates.
- **Ranked opportunities**: each candidate scored and sorted, with quick wins called out separately from the full list.
- **Transparent math**: hours freed, gross savings, year-one net after setup and running costs, and payback period, with the assumption list attached to every opportunity.
- **Guardrails per opportunity**: the human approvals that should remain (for example, staff send every reply themselves until accuracy is proven; pricing and complaints always go to a person).
- **Three sample businesses**: a freight brokerage, a dental practice, and an e-commerce shop, each with a precomputed example report in `examples/`.
- **Downloadable HTML report**: a standalone assessment document you can hand to a client or a manager.
- **Demo mode with no key**: the full flow works offline against the built-in knowledge base. An optional OpenAI-compatible provider (local servers included) can be configured by environment variables only.
- **Dark and light themes**, and no data leaves the machine in demo mode.

## Installation and Quick Start

Requirements: Python 3.12 (CI uses 3.12) and Git. The only runtime dependency is Flask.

### Linux and macOS

```bash
git clone https://github.com/Aaronj87/idlepoint.git
cd idlepoint
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Or the launcher, which creates the virtualenv on first run:

```bash
bash run.sh
```

### Windows PowerShell

```powershell
git clone https://github.com/Aaronj87/idlepoint.git
cd idlepoint
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Or simply:

```powershell
.\run.ps1
```

Then open **http://127.0.0.1:5000** and click a sample business to see a complete assessment in one click.

### Environment variables

All optional, and only needed for the AI-enhanced mode. Demo mode needs nothing.

| Variable | Purpose |
| --- | --- |
| `IDLEPOINT_AI_BASE_URL` | Base URL of an OpenAI-compatible endpoint (for example a local Ollama server). |
| `IDLEPOINT_AI_MODEL` | Model name to use. |
| `IDLEPOINT_AI_API_KEY` | Key for the endpoint, read from the environment only. It is never accepted from or sent to the browser. |
| `PORT` | Port to bind (default 5000). |

## Using Idlepoint

**Start with a sample.** Click Valley Freight Brokers, Brightpath Dental, or Trailhead Supply Co., then "Run the assessment". The results show the summary, headline estimates, quick wins, a savings chart, and the ranked opportunity list with full detail per item.

**Assess a real business.** Fill in the intake with your own numbers. Add individual tasks with the task rows if you want the estimate grounded in specific work rather than the general process library.

**Read the assumptions.** Each opportunity lists what the estimate assumes and what stays human-approved. If an assumption is wrong for your business, the honest move is to adjust the intake and rerun, not to trust the headline number.

**Download the report.** The full assessment is available as a standalone HTML report from the results page. Precomputed reports for the three samples are in `examples/`.

## Screenshots

The intake form with the sample businesses:

![Intake](docs/screenshots/01-intake.png)

The standalone assessment report for Valley Freight Brokers:

![Report](docs/screenshots/03-report.png)

## Technology stack

- Python 3.12, Flask 3
- Vanilla HTML, CSS, and JavaScript frontend
- pytest for tests, GitHub Actions for CI

## Architecture

- `app.py` is the Flask application and API (intake analysis, report generation, samples, config).
- `idlepoint/engine.py` matches the intake against the process knowledge base in `idlepoint/knowledge.py` and computes scores, savings, costs, and payback with stated assumptions.
- `idlepoint/report.py` renders the standalone HTML assessment. `idlepoint/samples.py` holds the three fictional sample businesses. `idlepoint/ai_provider.py` is the optional OpenAI-compatible client, configured by environment variables only.

## API summary

| Endpoint | Purpose |
| --- | --- |
| `GET /api/config` | Current mode (demo or AI) and configuration state |
| `GET /api/samples` | The sample businesses and their intakes |
| `POST /api/analyze` | Run an assessment for an intake |
| `POST /api/report` | Render the HTML report for an assessment |
| `GET /sample/<id>` | Precomputed report page for a sample business |

## Running the tests

```bash
python -m pytest -q
```

The suite (13 tests) covers the scoring engine, cost math, sample data integrity, and the frontend naming regression.

## Security and privacy

- **Local-first**: binds to 127.0.0.1, no accounts, no telemetry. In demo mode the app makes no network calls at all.
- **Keys stay in the environment**: the optional AI key is read from environment variables only, never accepted from the browser, never stored, and never sent anywhere except the endpoint you configured.
- **Business data is not persisted**: assessments are computed per request and returned; the app keeps no database of intakes.
- **Estimates are labeled**: the UI, the API response, and the report all carry the disclaimer that figures are estimates from stated assumptions, not verified results.

## Current limitations

- The knowledge base covers common office and operations processes. Niche industry workflows may match few or generic opportunities.
- Estimates are only as good as the intake. Vague descriptions produce broad estimates; the per-task rows exist to fix that.
- The AI-enhanced mode depends on the configured model's quality and is optional for a reason; the deterministic engine is the reference behavior.
- Single-user local tool; reports are static HTML by design, with no sharing or collaboration features.

## License

MIT. See [LICENSE](LICENSE).
