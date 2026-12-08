"""Idlepoint web app.

Run with:  python app.py
Then open: http://127.0.0.1:5000

Demo mode works with no configuration at all. To enable optional AI
summary wording, set IDLEPOINT_AI_BASE_URL, IDLEPOINT_AI_MODEL and
IDLEPOINT_AI_API_KEY in the environment (see README). Keys are read from
the environment only. They are never accepted from, or sent to, the
browser.
"""

import os

from flask import Flask, jsonify, render_template, request, Response

from idlepoint import ai_provider, engine
from idlepoint.report import build_report
from idlepoint.samples import SAMPLES, get_sample

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/config")
def config():
    cfg = ai_provider.ai_config()
    return jsonify({
        "mode": "ai" if cfg["configured"] else "demo",
        "ai_configured": cfg["configured"],
        "ai_model": cfg["model"] if cfg["configured"] else None,
    })


@app.get("/api/samples")
def samples():
    return jsonify([{"id": s["id"], "label": s["label"], "intake": s["intake"]}
                    for s in SAMPLES])


@app.post("/api/analyze")
def analyze():
    intake = request.get_json(force=True) or {}
    assessment = engine.analyze(intake, mode=ai_provider.mode_name())
    summary, used_mode = ai_provider.enrich_summary(assessment)
    assessment["mode"] = used_mode
    assessment["summary"] = summary
    return jsonify(assessment)


@app.post("/api/report")
def report():
    data = request.get_json(force=True) or {}
    assessment = data.get("assessment")
    if not assessment:
        intake = data.get("intake") or {}
        assessment = engine.analyze(intake, mode=ai_provider.mode_name())
        summary, used_mode = ai_provider.enrich_summary(assessment)
        assessment["mode"] = used_mode
        assessment["summary"] = summary
    html_text = build_report(assessment, assessment.get("summary", ""))
    filename = "idlepoint-assessment-%s.html" % engine.slugify(assessment["business"]["name"])
    return Response(html_text, mimetype="text/html",
                    headers={"Content-Disposition": "attachment; filename=%s" % filename})


@app.get("/sample/<sample_id>")
def sample_page(sample_id):
    sample = get_sample(sample_id)
    if not sample:
        return ("Unknown sample", 404)
    assessment = engine.analyze(sample["intake"], mode="demo")
    summary, _ = ai_provider.enrich_summary(assessment)
    return build_report(assessment, summary)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=False)
