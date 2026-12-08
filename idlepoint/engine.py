"""Deterministic analysis engine for Idlepoint.

Everything here is rule based and fully deterministic: the same intake
always produces the same assessment. That is deliberate. The demo mode
needs no API key, and every number can be traced back to a formula and a
set of stated assumptions.

Money math (per opportunity):
  annual_hours        = minutes_per_task * times_per_week * 52 / 60
  saved_hours         = annual_hours * automation_share
  gross_savings       = saved_hours * hourly_rate
  first_year_cost     = impl_cost + monthly_cost * 12
  net_first_year      = gross_savings - first_year_cost
  roi_pct             = net_first_year / first_year_cost * 100
  payback_months      = impl_cost / (gross_savings / 12 - monthly_cost)

Automation Opportunity Score (0-100):
  savings part      up to 40 points, scaled against 100,000 USD gross savings
  feasibility part  feasibility (0-100) scaled to 30 points
  complexity part   up to 15 points, simpler scores higher
  risk part         up to 15 points, lower risk scores higher
"""

import math
import re

from .knowledge import PATTERNS

WEEKS_PER_YEAR = 52


def compute_roi(minutes_per_task, times_per_week, hourly_rate, automation_share,
                impl_cost, monthly_cost):
    """Pure ROI math for one opportunity. Used by the engine and the tests."""
    annual_hours = minutes_per_task * times_per_week * WEEKS_PER_YEAR / 60.0
    saved_hours = annual_hours * automation_share
    gross_savings = saved_hours * hourly_rate
    first_year_cost = impl_cost + monthly_cost * 12
    net_first_year = gross_savings - first_year_cost
    roi_pct = (net_first_year / first_year_cost * 100.0) if first_year_cost > 0 else 0.0
    monthly_net = gross_savings / 12.0 - monthly_cost
    if monthly_net > 0 and impl_cost > 0:
        payback_months = impl_cost / monthly_net
    elif impl_cost <= 0:
        payback_months = 0.0
    else:
        payback_months = None
    return {
        "annual_hours": round(annual_hours, 1),
        "saved_hours": round(saved_hours, 1),
        "gross_savings": round(gross_savings, 2),
        "first_year_cost": round(first_year_cost, 2),
        "net_first_year": round(net_first_year, 2),
        "roi_pct": round(roi_pct, 1),
        "payback_months": (round(payback_months, 1) if payback_months is not None else None),
    }


def opportunity_score(gross_savings, feasibility, complexity, risk):
    """Combine savings, feasibility, complexity and risk into a 0-100 score."""
    savings_part = min(40.0, 40.0 * math.log10(1 + max(gross_savings, 0)) / math.log10(1 + 100000))
    feasibility_part = feasibility * 0.30
    complexity_part = (6 - complexity) / 5.0 * 15.0
    risk_part = (6 - risk) / 5.0 * 15.0
    return int(round(min(100.0, savings_part + feasibility_part + complexity_part + risk_part)))


def _text_of(intake):
    parts = [
        intake.get("description", ""),
        intake.get("operations", ""),
        intake.get("pain_points", ""),
        intake.get("software", ""),
    ]
    for task in intake.get("tasks", []):
        parts.append(task.get("name", ""))
    return " ".join(parts).lower()


def _match_pattern(pattern, intake, text):
    """Return (match_strength, matched_task_or_None)."""
    strength = 0
    for kw in pattern["keywords"]:
        if kw in text:
            strength += 10
    if intake.get("industry") in pattern["industries"]:
        strength += 8
    software = intake.get("software", "").lower()
    for signal in pattern["software_signals"]:
        if signal in software:
            strength += 6
    matched_task = None
    for task in intake.get("tasks", []):
        name = task.get("name", "").lower()
        if any(kw in name for kw in pattern["keywords"]):
            matched_task = task
            strength += 15
            break
    return strength, matched_task


def _build_opportunity(pattern, intake, task):
    hourly_rate = float(intake.get("hourly_rate") or 30)
    if task:
        minutes = float(task.get("minutes") or pattern["default_minutes"])
        per_week = float(task.get("per_week") or pattern["default_per_week"])
        basis = "Based on the task figures you entered: %g minutes each, %g times a week." % (minutes, per_week)
    else:
        minutes = pattern["default_minutes"]
        per_week = pattern["default_per_week"]
        basis = ("Based on typical figures for a business this size: %g minutes each, "
                 "%g times a week. Edit them in the ROI calculator to match your real numbers."
                 % (minutes, per_week))
    money = compute_roi(minutes, per_week, hourly_rate, pattern["automation_share"],
                        pattern["impl_cost"], pattern["monthly_cost"])
    score = opportunity_score(money["gross_savings"], pattern["feasibility"],
                              pattern["complexity"], pattern["risk"])
    assumptions = [
        "Loaded labor cost of $%g per hour (pay plus overhead), as entered." % hourly_rate,
        "The automation takes over about %d%% of the task time. The rest still needs a person."
        % round(pattern["automation_share"] * 100),
        "Setup cost of about $%s one time, plus about $%s a month in tools and hosting."
        % (format(pattern["impl_cost"], ","), format(pattern["monthly_cost"], ",")),
        basis,
        "Savings are estimates from these assumptions, not verified results.",
    ]
    return {
        "id": pattern["id"],
        "title": pattern["title"],
        "category": pattern["category"],
        "score": score,
        "feasibility": pattern["feasibility"],
        "complexity": pattern["complexity"],
        "risk": pattern["risk"],
        "automation_share": pattern["automation_share"],
        "minutes_per_task": minutes,
        "times_per_week": per_week,
        "impl_cost": pattern["impl_cost"],
        "monthly_cost": pattern["monthly_cost"],
        "money": money,
        "assumptions": assumptions,
        "tools": pattern["tools"],
        "models": pattern["models"],
        "blueprint": pattern["blueprint"],
        "risks": pattern["risks"],
        "approvals": pattern["approvals"],
        "current_steps": pattern["current_steps"],
        "proposed_steps": pattern["proposed_steps"],
        "quick_win": pattern["complexity"] <= 2 and pattern["feasibility"] >= 80
                     and money["payback_months"] is not None and money["payback_months"] <= 6,
    }


def _generic_opportunity(task, intake, index):
    """An opportunity for a user task that matched no known pattern."""
    hourly_rate = float(intake.get("hourly_rate") or 30)
    minutes = float(task.get("minutes") or 10)
    per_week = float(task.get("per_week") or 10)
    pattern_like = {
        "automation_share": 0.60, "feasibility": 70, "complexity": 3, "risk": 2,
        "impl_cost": 2500, "monthly_cost": 40,
    }
    money = compute_roi(minutes, per_week, hourly_rate, pattern_like["automation_share"],
                        pattern_like["impl_cost"], pattern_like["monthly_cost"])
    score = opportunity_score(money["gross_savings"], pattern_like["feasibility"],
                              pattern_like["complexity"], pattern_like["risk"])
    name = task.get("name", "Untitled task")
    return {
        "id": "custom_%d" % index,
        "title": "Workflow automation for: %s" % name,
        "category": "Custom",
        "score": score,
        "feasibility": pattern_like["feasibility"],
        "complexity": pattern_like["complexity"],
        "risk": pattern_like["risk"],
        "automation_share": pattern_like["automation_share"],
        "minutes_per_task": minutes,
        "times_per_week": per_week,
        "impl_cost": pattern_like["impl_cost"],
        "monthly_cost": pattern_like["monthly_cost"],
        "money": money,
        "assumptions": [
            "Loaded labor cost of $%g per hour, as entered." % hourly_rate,
            "A cautious 60% of this task is assumed automatable until it is mapped in detail.",
            "Setup cost of about $2,500 one time, plus about $40 a month in tools.",
            "Based on the task figures you entered: %g minutes each, %g times a week." % (minutes, per_week),
            "Savings are estimates from these assumptions, not verified results.",
        ],
        "tools": ["An automation tool (n8n, Make or Zapier) to move the work between steps",
                  "The systems you already use, connected by API or export"],
        "models": ["Rules first for anything predictable",
                   "An LLM only for the judgment steps, with a person checking its output"],
        "blueprint": ["Write down the exact steps of the task as it happens today",
                      "Mark which steps are pure copying or checking, those go first",
                      "Connect the tools so information moves without retyping",
                      "Add a review step where a person checks the output",
                      "Run it alongside the manual way for two weeks, then compare times"],
        "risks": ["Unmapped exceptions are where custom automations usually break",
                  "If the process changes often, the automation needs upkeep"],
        "approvals": ["A person reviews the output until it has a clean track record"],
        "current_steps": ["The task is done by hand, start to finish",
                          "Information is copied or re-entered along the way",
                          "Output waits on whoever does the task"],
        "proposed_steps": ["The task is triggered automatically",
                           "The mechanical steps run on their own",
                           "A person reviews and approves the result"],
        "quick_win": False,
    }


def analyze(intake, mode="demo"):
    """Run the full assessment for one intake dict. Deterministic."""
    text = _text_of(intake)
    opportunities = []
    used_tasks = set()
    for pattern in PATTERNS:
        strength, matched_task = _match_pattern(pattern, intake, text)
        if strength >= 18:
            opp = _build_opportunity(pattern, intake, matched_task)
            opportunities.append(opp)
            if matched_task is not None:
                used_tasks.add(id(matched_task))
    for i, task in enumerate(intake.get("tasks", [])):
        if id(task) not in used_tasks and task.get("name"):
            opportunities.append(_generic_opportunity(task, intake, i))
    opportunities.sort(key=lambda o: o["score"], reverse=True)

    total_gross = round(sum(o["money"]["gross_savings"] for o in opportunities), 2)
    total_cost = round(sum(o["money"]["first_year_cost"] for o in opportunities), 2)
    total_saved_hours = round(sum(o["money"]["saved_hours"] for o in opportunities), 1)
    totals = {
        "gross_savings": total_gross,
        "first_year_cost": total_cost,
        "net_first_year": round(total_gross - total_cost, 2),
        "saved_hours": total_saved_hours,
        "opportunity_count": len(opportunities),
    }
    # Quick wins are the three best scoring low complexity opportunities,
    # not everything that happens to pay back quickly at high volumes.
    quick_wins = [o for o in opportunities if o["quick_win"]][:3]
    roadmap = _build_roadmap(opportunities)
    return {
        "business": {
            "name": intake.get("business_name") or "Your business",
            "industry": intake.get("industry") or "general",
            "employees": intake.get("employees"),
            "hourly_rate": intake.get("hourly_rate"),
        },
        "mode": mode,
        "totals": totals,
        "opportunities": opportunities,
        "quick_wins": [o["id"] for o in quick_wins],
        "roadmap": roadmap,
        "disclaimer": ("Every figure in this assessment is an estimate built from the "
                       "assumptions shown with it. Nothing here is a verified result. "
                       "Real savings depend on your actual volumes, wages and tools."),
    }


def _build_roadmap(opportunities):
    """Split ranked opportunities into three plain phases."""
    quick = [o for o in opportunities if o["quick_win"]]
    rest = [o for o in opportunities if not o["quick_win"]]
    mid = rest[:3]
    later = rest[3:]
    phases = []
    if quick:
        phases.append({"phase": "Phase 1: Quick wins (weeks 1-4)",
                       "items": [o["title"] for o in quick],
                       "note": "Low complexity, fast payback. Start here to build confidence."})
    if mid:
        phases.append({"phase": "Phase 2: Core improvements (months 2-3)",
                       "items": [o["title"] for o in mid],
                       "note": "Bigger savings that need some setup and staff training."})
    if later:
        phases.append({"phase": "Phase 3: Larger projects (months 4-6)",
                       "items": [o["title"] for o in later],
                       "note": "Higher complexity or risk. Do these once the earlier wins are running."})
    return phases


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
