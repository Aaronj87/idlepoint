"""Optional AI provider support.

Idlepoint works fully in demo mode with no key. If the operator sets an
OpenAI compatible endpoint in the environment, the app can ask that model
to write a short plain language summary of an assessment. The numbers,
scores and blueprints always come from the deterministic engine. The
model only words a summary, and any failure falls back to demo text.

Configuration (environment variables only, never committed, never sent
back to the browser):
  IDLEPOINT_AI_BASE_URL   for example http://localhost:11434/v1 (Ollama)
                          or https://api.openai.com/v1
  IDLEPOINT_AI_MODEL      for example llama3.1 or gpt-4o-mini
  IDLEPOINT_AI_API_KEY    your key; local endpoints can use any value

Local LLMs: Ollama serves an OpenAI compatible API at
http://localhost:11434/v1 and LM Studio at http://localhost:1234/v1.
Both work with this module unchanged.
"""

import json
import os
import urllib.request


def ai_config():
    base = os.environ.get("IDLEPOINT_AI_BASE_URL", "").rstrip("/")
    model = os.environ.get("IDLEPOINT_AI_MODEL", "")
    key = os.environ.get("IDLEPOINT_AI_API_KEY", "")
    return {"base_url": base, "model": model, "api_key": key,
            "configured": bool(base and model)}


def mode_name():
    return "ai" if ai_config()["configured"] else "demo"


def enrich_summary(assessment):
    """Return a short narrative summary. Uses the configured model when
    available, otherwise builds one from the assessment data. Never
    raises: any provider problem falls back to the built in text."""
    fallback = _fallback_summary(assessment)
    cfg = ai_config()
    if not cfg["configured"]:
        return fallback, "demo"
    try:
        top = assessment["opportunities"][:3]
        facts = {
            "business": assessment["business"]["name"],
            "industry": assessment["business"]["industry"],
            "estimated_annual_savings": assessment["totals"]["gross_savings"],
            "estimated_hours_saved": assessment["totals"]["saved_hours"],
            "top_opportunities": [o["title"] for o in top],
        }
        prompt = (
            "Write a plain, short summary (about 90 words) of this business automation "
            "assessment for the business owner. Use only the facts given. Call the money "
            "figures estimates. Do not invent numbers. Facts: " + json.dumps(facts)
        )
        payload = json.dumps({
            "model": cfg["model"],
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3,
        }).encode("utf-8")
        req = urllib.request.Request(
            cfg["base_url"] + "/chat/completions",
            data=payload,
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + (cfg["api_key"] or "local")},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
        if text:
            return text, "ai"
    except Exception:
        pass
    return fallback, "demo"


def _fallback_summary(assessment):
    totals = assessment["totals"]
    top = assessment["opportunities"][0] if assessment["opportunities"] else None
    if not top:
        return ("No strong automation matches were found from the information provided. "
                "Add more detail about repetitive tasks and the assessment will find more.")
    return (
        "This assessment found %d automation opportunities for %s, with an estimated "
        "$%s a year in labor savings (about %s hours) if all of them were put in place. "
        "The strongest single opportunity is %s. Every figure is an estimate based on "
        "the assumptions listed with each opportunity, not a verified result."
        % (totals["opportunity_count"], assessment["business"]["name"],
           format(int(totals["gross_savings"]), ","), format(int(totals["saved_hours"]), ","),
           top["title"])
    )
