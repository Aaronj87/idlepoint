# Research notes: competitors and the name

Written before development, December 2026. Short on purpose: enough to
position the product honestly, then build.

**Rename note (2026-12-07):** this project was renamed from the working
name "AutoScout AI" to **Idlepoint** on 2026-12-07. The original working
name turned out to be blocked by AutoScout24's registered marks (see the
name section below), and a two round name screen of 30 candidate names
found Idlepoint completely clear: no product, company, GitHub project,
or registered mark using it. The name section below is kept as the
historical record of why the original working name was dropped.

## Who else does something like this

**Enterprise RPA suites (UiPath Automation Hub, Automation Anywhere, SS&C Blue Prism).**
Automation Hub is the heavyweight reference point. Employees submit
automation ideas, the platform runs a detailed assessment algorithm
(feasibility, automation potential, ease of implementation) and an ROI
calculator, and ideas move through a managed pipeline. Strengths: deep,
proven scoring. Limits for a small business: it is an enterprise product
sold with the vendor's RPA platform, priced and set up accordingly, and
the "answer" tends to point at that vendor's robots. A ten person
business will never touch it.

**Agency and consultant lead generation calculators (many).**
A crowded field of free web tools: slider based AI ROI calculators,
60 second business audits, and AI readiness assessments published by
automation agencies. Typical pattern: a few sliders, a big savings
number, then a form asking for contact details so the agency can sell
the work. Some are honest about assumptions, many are not: fixed hidden
rates, no per opportunity breakdown, no implementation plan, and the
result is a sales pitch rather than a document you can act on without
them. There is also at least one popular n8n workflow template that does
this with four chained LLM agents; it needs a paid API key, runs at
roughly 20 to 30 cents an analysis, and is aimed at consultants
generating leads, not at owners who want to self serve.

**Generic AI chatbots (ChatGPT and similar).**
You can paste a business description into a chatbot and get automation
ideas. What you do not get: consistent numbers, stated assumptions, the
same answer twice, a score you can compare across ideas, a workflow
diagram, or a document you can hand to a partner or a bank. The output
quality depends entirely on how good your prompt was.

## The original working name: "AutoScout AI" carried real risk

Findings, stated factually:

- "AUTO SCOUT" is a registered European Union trademark of AutoScout24
  GmbH (EUIPO application 007397243, registered, filed 2008). Its
  classes are not limited to cars: they include class 9 (software),
  class 35 (advertising and business services) and class 42 (computer
  and software services), which are close to what this app does.
- AutoScout24 is a large, well known European car marketplace brand, and
  its owner has a history of enforcing its marks, including WIPO domain
  disputes over confusingly similar names.
- "AutoScout" plus a generic suffix like "AI" is unlikely to be treated
  as a clearly different mark, especially in software and business
  services classes.

**Recommendation (followed):** do not launch under the AutoScout name.
The project was renamed to Idlepoint on 2026-12-07 after a two round
name screen (see NAME-SCREEN-2026-12-07.md) found Idlepoint clear. This
research is not legal advice.

## How Idlepoint is different

1. **Deterministic first.** A curated pattern knowledge base and fixed
   formulas produce the same assessment for the same input, every time,
   with no API key and no per run cost. An optional AI model can word a
   summary, but it never invents the numbers.
2. **Every number shows its assumptions.** Labor rate, minutes, weekly
   frequency, the share of the task assumed automatable, setup and
   running costs. Change them in the ROI calculator and everything
   updates. Vendor calculators usually hide these.
3. **Built for the business doing the work, not for a sales funnel.**
   No contact form, no lead capture, nothing leaves the machine in demo
   mode. The output is a blueprint a small team can follow with common
   tools, including open source ones like n8n and local models through
   Ollama.
4. **Risk and human approval are part of the score.** Each opportunity
   carries a risk rating and explicit points where a person must stay in
   the loop. Most calculators only rank by savings.
5. **Vendor neutral recommendations.** Tools and models are suggested
   because they fit the pattern, including free and local options. The
   app is not a front end for one RPA platform.
6. **Estimates are labeled as estimates.** The word "verified" is never
   attached to a projected saving anywhere in the product.
