# Idlepoint

**Find the work worth automating.**

Idlepoint is an open source automation opportunity finder for small
and mid sized businesses. Describe your business, your repetitive tasks
and what your time costs, and it produces a ranked, costed automation
assessment: what to automate first, what it would probably save, what it
would cost, how to build it step by step, and where a person needs to
stay in the loop.

It runs entirely on your own machine in demo mode. No account, no API
key, no data leaving the computer.

> **A note on the name.** This project was renamed to **Idlepoint** on
> 2026-12-07. Its original working name turned out to be blocked by a
> registered trademark covering software and business service classes,
> and a two round name screen then found Idlepoint completely clear.
> See [RESEARCH.md](RESEARCH.md) for the full findings.

## What you see when it runs

The app opens as a single two panel page, in light mode with a dark
mode toggle in the header. On the left is the intake panel: one click
sample business buttons, fields for the business name, industry, team
size and labor cost, notes on operations and pain points, and a list of
repetitive tasks with minutes per task and times per week. On the right
is the results panel. Before you run anything it explains what will
appear there. After you click "Run the assessment" it fills with a short
summary, four headline cards (estimated savings per year, estimated
hours freed per year, estimated net after year one costs, and the
number of opportunities found), the quick wins, a savings bar chart,
the ranked opportunity list with a step by step blueprint for each one,
a current versus proposed workflow diagram with a score profile radar
chart, the phased roadmap, the interactive ROI calculator, and a button
to download the full report as a print ready HTML file.

## What it does

- **Structured intake.** Industry, team size, operations, pain points,
  the software you already use, and a task list with minutes per task
  and times per week. Three realistic sample businesses (a freight
  brokerage, a dental practice, an online store) load with one click.
- **Personalized opportunities.** A curated knowledge base of ten
  automation patterns (invoice processing, email triage, scheduling,
  data entry between systems, report generation, FAQ handling,
  inventory alerts, lead follow-up, quote drafts, review requests) is
  matched against your intake. Tasks that match nothing known still get
  a cautious custom assessment.
- **Automation Opportunity Score.** Every opportunity is scored 0 to
  100 from four things: estimated savings, feasibility, complexity and
  risk. The formula is in the code and in this README, not hidden.
- **Honest money math.** Estimated time and cost savings with every
  assumption printed next to the number: labor rate, task volume, the
  share of the task assumed automatable, setup cost and running cost.
  Figures are always labeled estimates, never verified results.
- **Automation Blueprints.** A step by step implementation plan for
  each opportunity, with recommended tools, where an AI model helps and
  where it does not, the risks, and the exact points that require human
  approval.
- **Quick Wins view.** The three best scoring low complexity
  opportunities, the ones to do first.
- **Workflow visualization.** Current versus proposed workflow diagrams
  for each opportunity, drawn as inline SVG, plus a score profile radar
  chart and a savings bar chart.
- **Interactive ROI calculator.** Sliders for labor cost, automation
  share and setup cost level. Every opportunity, score and total
  updates in real time, using the same formulas as the server.
- **Prioritized roadmap.** Opportunities grouped into three phases:
  quick wins, core improvements, larger projects.
- **Exportable assessment.** Download a professional, print ready HTML
  report (print it to PDF from the browser) with the full detail.
  Two finished examples are in the [examples](examples) folder.

## How it is different

Most tools in this space are one of three things: enterprise RPA
suites that assume you are buying their platform, agency calculators
built to capture your contact details, or a chatbot prompt that gives
different numbers every time you ask. Idlepoint is different in five
ways:

1. **Deterministic.** Same input, same assessment, every time. The
   scoring and money math are fixed formulas in plain Python.
2. **Assumptions are shown, not buried.** Every figure can be traced
   and re-run with your own numbers in the ROI calculator.
3. **No sales funnel.** No signup, no lead capture, nothing is sent
   anywhere in demo mode.
4. **Risk and human approval are scored, not footnoted.** Each
   opportunity states plainly where a person must check the work.
5. **Vendor neutral.** Recommendations include open source tools like
   n8n and local models through Ollama alongside commercial options,
   because the fit matters more than the brand.

The full competitor and naming research is in [RESEARCH.md](RESEARCH.md).

## Quick start

You need Python 3.10 or newer.

```bash
git clone <your fork url>
cd idlepoint
bash run.sh
```

Then open http://127.0.0.1:5000 in your browser.

On Windows, run `run.ps1` in PowerShell instead of `run.sh`. It does
the same thing: creates the virtual environment on first run, installs
the requirements, and starts the app. The manual steps below also work
in WSL; in plain Windows PowerShell or Command Prompt, use the
`.venv\Scripts\` paths in place of `.venv/bin/`.

Or by hand:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
```

Click a sample business, then "Run the assessment". That is the whole
demo. It works offline and with no keys set.

## The math, in the open

Per opportunity:

- Annual hours = minutes per task x times per week x 52 / 60
- Saved hours = annual hours x automatable share for that pattern
- Gross savings = saved hours x loaded hourly labor cost
- First year cost = setup cost + monthly running cost x 12
- Net, ROI and payback all follow from those four numbers

Opportunity Score (0 to 100):

- up to 40 points for gross savings (log scaled, full marks at $100k)
- up to 30 points for feasibility
- up to 15 points for low complexity
- up to 15 points for low risk

The browser ROI calculator uses exactly the same formulas, implemented
in `static/app.js`, and the test suite checks the Python side against
hand computed values.

## Optional: connect an AI model

Demo mode is complete without this. If you want the short summary at
the top of an assessment worded by a model instead of the built in
text, point Idlepoint at any OpenAI compatible endpoint. The numbers,
scores and blueprints never come from the model, only the summary
paragraph does, and the UI states which mode produced the assessment.

```bash
export IDLEPOINT_AI_BASE_URL="http://localhost:11434/v1"   # Ollama example
export IDLEPOINT_AI_MODEL="llama3.1"
export IDLEPOINT_AI_API_KEY="local"                        # any value for local servers
.venv/bin/python app.py
```

Works the same with LM Studio (http://localhost:1234/v1) or a hosted
provider such as OpenAI (https://api.openai.com/v1) with your real key.
Keys are read from the environment only. They are never stored in the
repo, never accepted from the browser, and never sent back to it. If
the provider is unreachable, the app quietly falls back to the built in
summary and labels the assessment as demo mode.

## Architecture

![Architecture diagram](docs/architecture.svg)

- `app.py` - Flask server and API routes. The only dependency beyond
  the standard library.
- `idlepoint/engine.py` - deterministic matching, scoring, ROI math,
  roadmap and quick win selection.
- `idlepoint/knowledge.py` - the pattern knowledge base. Costs, scores,
  blueprints, risks and approval points live here as data, so improving
  the product mostly means improving this file.
- `idlepoint/samples.py` - the three sample businesses.
- `idlepoint/ai_provider.py` - optional OpenAI compatible provider,
  environment configured, standard library HTTP only.
- `idlepoint/report.py` - self contained print ready HTML report.
- `templates/` and `static/` - the dashboard UI. Vanilla HTML, CSS and
  JavaScript, no build step, charts and diagrams are inline SVG
  generated in the browser. Light and dark modes included.

## Tests

```bash
.venv/bin/python -m pytest tests/ -q
```

The suite covers the ROI formulas against hand computed values, score
bounds, pattern matching for all three sample businesses, ranking and
totals consistency, report contents, and that demo mode works with no
environment variables set.

## Examples

Finished assessments for two of the sample businesses are in the
[examples](examples) folder. Open them in any browser:

- `examples/assessment-valley-freight.html`
- `examples/assessment-brightpath-dental.html`

## Privacy

In demo mode the app stores nothing and sends nothing anywhere. Intake
data lives in the browser tab and in the request that produces your
assessment. If you configure an AI provider, only a short fact summary
(business name, industry, totals and top opportunity titles) is sent to
that endpoint to word the summary paragraph. Review your provider's
terms before sending anything sensitive.

## License

MIT. See [LICENSE](LICENSE).

## Status and limits

Version 1.0. Known limits, stated plainly:

- Pattern matching is keyword and industry based. It is transparent and
  predictable, but it will miss unusual phrasing. Adding patterns to
  `knowledge.py` is the intended way to extend it.
- Default task volumes for matched patterns are typical small business
  figures. Edit them with the ROI calculator for a serious decision.
- The report is HTML. PDF comes from the browser's print dialog, which
  keeps the dependency list at one package.
