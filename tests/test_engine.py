"""Tests for the Idlepoint deterministic engine.

The ROI expectations below were computed by hand from the formulas in
idlepoint/engine.py, not copied from the code's own output.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from idlepoint import engine
from idlepoint.report import build_report
from idlepoint.samples import SAMPLES


def test_roi_math_hand_computed():
    # 30 min per task, 10 times a week, $40/hr, half automated,
    # $1,200 setup, $25/month running.
    # annual hours = 30 * 10 * 52 / 60 = 260; saved = 130 hours
    # gross = 130 * 40 = $5,200; first year cost = 1200 + 300 = $1,500
    # net = $3,700; ROI = 3700 / 1500 = 246.7%
    # monthly net = 5200/12 - 25 = 408.33; payback = 1200 / 408.33 = 2.9 months
    r = engine.compute_roi(30, 10, 40, 0.5, 1200, 25)
    assert r["annual_hours"] == 260.0
    assert r["saved_hours"] == 130.0
    assert r["gross_savings"] == 5200.0
    assert r["first_year_cost"] == 1500.0
    assert r["net_first_year"] == 3700.0
    assert r["roi_pct"] == 246.7
    assert r["payback_months"] == 2.9


def test_roi_no_payback_when_running_cost_eats_savings():
    r = engine.compute_roi(5, 1, 20, 0.5, 5000, 500)
    assert r["payback_months"] is None
    assert r["net_first_year"] < 0


def test_score_bounds_and_cap():
    assert engine.opportunity_score(0, 0, 5, 5) == 6  # 0 + 0 + 3 + 3
    assert engine.opportunity_score(100000, 100, 1, 1) == 100
    assert engine.opportunity_score(0, 100, 1, 1) == 60
    for gross in (0, 500, 5000, 50000, 10 ** 9):
        s = engine.opportunity_score(gross, 50, 3, 3)
        assert 0 <= s <= 100


def test_deterministic():
    intake = SAMPLES[0]["intake"]
    first = engine.analyze(intake)
    second = engine.analyze(intake)
    assert first == second


def test_pattern_matching_logistics():
    result = engine.analyze(SAMPLES[0]["intake"])
    ids = [o["id"] for o in result["opportunities"]]
    assert "invoice_processing" in ids
    assert "data_entry_sync" in ids
    assert "report_generation" in ids
    assert "email_triage" in ids


def test_pattern_matching_dental():
    result = engine.analyze(SAMPLES[1]["intake"])
    ids = [o["id"] for o in result["opportunities"]]
    assert "scheduling" in ids
    assert "review_requests" in ids


def test_pattern_matching_ecommerce():
    result = engine.analyze(SAMPLES[2]["intake"])
    ids = [o["id"] for o in result["opportunities"]]
    assert "faq_support" in ids
    assert "inventory_alerts" in ids
    assert "invoice_processing" in ids


def test_unmatched_task_becomes_custom_opportunity():
    intake = {
        "business_name": "Test Co", "industry": "general", "hourly_rate": 30,
        "description": "", "operations": "", "pain_points": "", "software": "",
        "tasks": [{"name": "Water the office plants", "minutes": 15, "per_week": 2}],
    }
    result = engine.analyze(intake)
    titles = [o["title"] for o in result["opportunities"]]
    assert any("Water the office plants" in t for t in titles)


def test_ranking_and_totals_consistency():
    for sample in SAMPLES:
        result = engine.analyze(sample["intake"])
        scores = [o["score"] for o in result["opportunities"]]
        assert scores == sorted(scores, reverse=True)
        total = round(sum(o["money"]["gross_savings"] for o in result["opportunities"]), 2)
        assert result["totals"]["gross_savings"] == total
        assert result["totals"]["opportunity_count"] == len(result["opportunities"])
        assert result["roadmap"], "roadmap should not be empty"
        for qid in result["quick_wins"]:
            assert qid in [o["id"] for o in result["opportunities"]]


def test_every_opportunity_has_blueprint_and_assumptions():
    for sample in SAMPLES:
        result = engine.analyze(sample["intake"])
        assert len(result["opportunities"]) >= 3
        for opp in result["opportunities"]:
            assert len(opp["blueprint"]) >= 4
            assert opp["assumptions"], "assumptions must be shown"
            assert any("estimate" in a.lower() for a in opp["assumptions"])
            assert opp["current_steps"] and opp["proposed_steps"]
            assert opp["risks"] and opp["approvals"]


def test_report_contains_disclaimer_and_business():
    result = engine.analyze(SAMPLES[0]["intake"])
    html_text = build_report(result, "A summary.")
    assert "Valley Freight Brokers" in html_text
    assert "Estimates, not verified results" in html_text
    assert "Invoice intake" in html_text
    assert "Implementation blueprint" in html_text


def test_demo_mode_needs_no_environment(monkeypatch):
    for var in ("IDLEPOINT_AI_BASE_URL", "IDLEPOINT_AI_MODEL", "IDLEPOINT_AI_API_KEY"):
        monkeypatch.delenv(var, raising=False)
    from idlepoint import ai_provider
    assert ai_provider.mode_name() == "demo"
    result = engine.analyze(SAMPLES[2]["intake"], mode=ai_provider.mode_name())
    summary, used = ai_provider.enrich_summary(result)
    assert used == "demo"
    assert "Trailhead Supply" in summary
