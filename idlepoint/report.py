"""Build a standalone, print ready HTML assessment report.

The report is a single self contained HTML file with inline styles. Open
it in a browser and use Print, then Save as PDF, to get a PDF copy. No
external assets, no heavy PDF library.
"""

import html

from .knowledge import INDUSTRY_LABELS


def _money(value):
    return "$" + format(int(round(value)), ",")


def _opp_section(opp, rank):
    m = opp["money"]
    payback = ("about %s months" % m["payback_months"]) if m["payback_months"] is not None else "not within year one on these assumptions"
    blueprint = "".join("<li>%s</li>" % html.escape(s) for s in opp["blueprint"])
    assumptions = "".join("<li>%s</li>" % html.escape(a) for a in opp["assumptions"])
    risks = "".join("<li>%s</li>" % html.escape(r) for r in opp["risks"])
    approvals = "".join("<li>%s</li>" % html.escape(a) for a in opp["approvals"])
    tools = "".join("<li>%s</li>" % html.escape(t) for t in opp["tools"])
    models = "".join("<li>%s</li>" % html.escape(t) for t in opp["models"])
    current = " &rarr; ".join(html.escape(s) for s in opp["current_steps"])
    proposed = " &rarr; ".join(html.escape(s) for s in opp["proposed_steps"])
    return """
<section class="opp">
  <h3>%d. %s</h3>
  <p class="meta">Category: %s &nbsp;|&nbsp; Opportunity Score: <strong>%d / 100</strong>
     &nbsp;|&nbsp; Feasibility: %d / 100 &nbsp;|&nbsp; Complexity: %d / 5
     &nbsp;|&nbsp; Risk: %d / 5</p>
  <table>
    <tr><th>Estimated hours saved per year</th><td>%s</td></tr>
    <tr><th>Estimated gross savings per year</th><td>%s</td></tr>
    <tr><th>Estimated first year cost</th><td>%s</td></tr>
    <tr><th>Estimated net, first year</th><td>%s</td></tr>
    <tr><th>Estimated ROI, first year</th><td>%s%%</td></tr>
    <tr><th>Estimated payback</th><td>%s</td></tr>
  </table>
  <h4>Workflow, before and after</h4>
  <p><strong>Now:</strong> %s</p>
  <p><strong>Proposed:</strong> %s</p>
  <h4>Implementation blueprint</h4>
  <ol>%s</ol>
  <h4>Recommended tools</h4>
  <ul>%s</ul>
  <h4>Recommended models and AI use</h4>
  <ul>%s</ul>
  <h4>Risks</h4>
  <ul>%s</ul>
  <h4>Human approval requirements</h4>
  <ul>%s</ul>
  <h4>Assumptions behind the numbers</h4>
  <ul>%s</ul>
</section>
""" % (rank, html.escape(opp["title"]), html.escape(opp["category"]), opp["score"],
       opp["feasibility"], opp["complexity"], opp["risk"],
       format(int(m["saved_hours"]), ","), _money(m["gross_savings"]),
       _money(m["first_year_cost"]), _money(m["net_first_year"]), m["roi_pct"],
       payback, current, proposed, blueprint, tools, models, risks, approvals, assumptions)


def build_report(assessment, summary_text=""):
    business = assessment["business"]
    totals = assessment["totals"]
    industry = INDUSTRY_LABELS.get(business["industry"], business["industry"])
    mode_note = ("Assessment produced in demo mode (deterministic rule based engine, no AI model used)."
                 if assessment["mode"] == "demo"
                 else "Summary wording assisted by a configured AI model. All figures come from the deterministic engine.")
    opp_sections = "\n".join(_opp_section(o, i + 1) for i, o in enumerate(assessment["opportunities"]))
    roadmap_items = ""
    for phase in assessment["roadmap"]:
        items = "".join("<li>%s</li>" % html.escape(t) for t in phase["items"])
        roadmap_items += "<h4>%s</h4><p>%s</p><ul>%s</ul>" % (
            html.escape(phase["phase"]), html.escape(phase["note"]), items)
    quick = [o for o in assessment["opportunities"] if o["id"] in assessment["quick_wins"]]
    quick_list = "".join("<li>%s (score %d)</li>" % (html.escape(o["title"]), o["score"]) for o in quick) or "<li>None stood out on these assumptions.</li>"
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Automation Assessment - %s</title>
<style>
  body { font-family: Georgia, 'Times New Roman', serif; color: #1c2333; margin: 40px auto; max-width: 820px; padding: 0 20px; line-height: 1.5; }
  h1 { font-size: 28px; margin-bottom: 4px; }
  h2 { font-size: 20px; border-bottom: 3px solid #6c4bd8; padding-bottom: 4px; margin-top: 36px; }
  h3 { font-size: 17px; margin-bottom: 2px; }
  h4 { font-size: 14px; margin: 14px 0 4px; text-transform: uppercase; letter-spacing: 0.04em; color: #5546a8; }
  .brand { color: #6c4bd8; font-weight: bold; letter-spacing: 0.08em; font-size: 13px; text-transform: uppercase; }
  .meta { color: #5a6379; font-size: 13px; }
  table { border-collapse: collapse; margin: 8px 0; }
  th, td { border: 1px solid #d5d9e4; padding: 5px 12px; text-align: left; font-size: 14px; }
  th { background: #f0eefc; }
  .totals { background: #f6f5fd; border: 1px solid #d9d3f5; padding: 14px 18px; border-radius: 8px; }
  .disclaimer { background: #fdf6e3; border: 1px solid #e8d48b; padding: 10px 14px; border-radius: 8px; font-size: 13px; }
  .opp { border-top: 1px solid #e2e5ee; padding-top: 10px; }
  @media print { body { margin: 10px; } .opp { page-break-inside: avoid; } }
</style>
</head>
<body>
<p class="brand">Idlepoint - Automation Assessment</p>
<h1>%s</h1>
<p class="meta">Industry: %s &nbsp;|&nbsp; Team size: %s &nbsp;|&nbsp; %s</p>
<p class="disclaimer"><strong>Estimates, not verified results.</strong> %s</p>
<h2>Summary</h2>
<p>%s</p>
<div class="totals">
  <p><strong>Estimated gross savings if all opportunities are adopted:</strong> %s per year<br>
  <strong>Estimated time freed:</strong> %s hours per year<br>
  <strong>Estimated first year cost of all of them together:</strong> %s<br>
  <strong>Estimated net position after year one:</strong> %s</p>
</div>
<h2>Quick wins</h2>
<ul>%s</ul>
<h2>Prioritized roadmap</h2>
%s
<h2>Opportunities in detail</h2>
%s
<p class="meta">Generated by Idlepoint. Figures are estimates with stated assumptions. Review each blueprint with the people who do the work before committing money.</p>
</body>
</html>
""" % (
        html.escape(business["name"]), html.escape(business["name"]), html.escape(industry),
        html.escape(str(business.get("employees") or "not given")), html.escape(mode_note),
        html.escape(assessment["disclaimer"]), html.escape(summary_text),
        _money(totals["gross_savings"]), format(int(totals["saved_hours"]), ","),
        _money(totals["first_year_cost"]), _money(totals["net_first_year"]),
        quick_list, roadmap_items, opp_sections,
    )
