"use strict";

/* Idlepoint dashboard.
   The ROI functions below mirror idlepoint/engine.py exactly, so the
   interactive calculator and the server agree on every number. */

let assessment = null;

const $ = (id) => document.getElementById(id);
const money = (v) => "$" + Math.round(v).toLocaleString("en-US");

function computeROI(minutes, perWeek, rate, share, implCost, monthlyCost) {
  const annualHours = minutes * perWeek * 52 / 60;
  const savedHours = annualHours * share;
  const gross = savedHours * rate;
  const firstYearCost = implCost + monthlyCost * 12;
  const net = gross - firstYearCost;
  const roi = firstYearCost > 0 ? net / firstYearCost * 100 : 0;
  const monthlyNet = gross / 12 - monthlyCost;
  let payback = null;
  if (implCost <= 0) payback = 0;
  else if (monthlyNet > 0) payback = implCost / monthlyNet;
  return { annualHours, savedHours, gross, firstYearCost, net, roi, payback };
}

function opportunityScore(gross, feasibility, complexity, risk) {
  const savingsPart = Math.min(40, 40 * Math.log10(1 + Math.max(gross, 0)) / Math.log10(1 + 100000));
  return Math.round(Math.min(100, savingsPart + feasibility * 0.30 + (6 - complexity) / 5 * 15 + (6 - risk) / 5 * 15));
}

/* ---------- theme ---------- */
$("theme-toggle").addEventListener("click", () => {
  const html = document.documentElement;
  const next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
  html.setAttribute("data-theme", next);
  $("theme-toggle").textContent = next === "dark" ? "Light mode" : "Dark mode";
  try { localStorage.setItem("idlepoint-theme", next); } catch (e) {}
});
try {
  const saved = localStorage.getItem("idlepoint-theme");
  if (saved) {
    document.documentElement.setAttribute("data-theme", saved);
    $("theme-toggle").textContent = saved === "dark" ? "Light mode" : "Dark mode";
  }
} catch (e) {}

/* ---------- mode badge ---------- */
fetch("/api/config").then(r => r.json()).then(cfg => {
  const badge = $("mode-badge");
  if (cfg.ai_configured) {
    badge.textContent = "AI provider configured: " + (cfg.ai_model || "custom model");
    badge.classList.add("ai");
  } else {
    badge.textContent = "Demo mode: no API key needed";
  }
}).catch(() => { $("mode-badge").textContent = "Demo mode"; });

/* ---------- tasks ---------- */
function addTaskRow(task) {
  const row = document.createElement("div");
  row.className = "task-row";
  row.innerHTML =
    '<input type="text" class="t-name" placeholder="Task name, for example: Process invoices">' +
    '<input type="number" class="t-min" min="1" placeholder="Min">' +
    '<input type="number" class="t-per" min="1" placeholder="/week">' +
    '<button type="button" class="task-remove" title="Remove task">&times;</button>';
  if (task) {
    row.querySelector(".t-name").value = task.name || "";
    row.querySelector(".t-min").value = task.minutes || "";
    row.querySelector(".t-per").value = task.per_week || "";
  }
  row.querySelector(".task-remove").addEventListener("click", () => row.remove());
  $("task-rows").appendChild(row);
}
$("add-task").addEventListener("click", () => addTaskRow());

/* ---------- samples ---------- */
fetch("/api/samples").then(r => r.json()).then(samples => {
  const wrap = $("sample-buttons");
  samples.forEach(s => {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = s.label;
    b.addEventListener("click", () => fillForm(s.intake));
    wrap.appendChild(b);
  });
});

function fillForm(intake) {
  $("f-name").value = intake.business_name || "";
  $("f-industry").value = intake.industry || "general";
  $("f-employees").value = intake.employees || "";
  $("f-rate").value = intake.hourly_rate || 30;
  $("f-description").value = intake.description || "";
  $("f-operations").value = intake.operations || "";
  $("f-pain").value = intake.pain_points || "";
  $("f-software").value = intake.software || "";
  $("task-rows").innerHTML = "";
  (intake.tasks || []).forEach(addTaskRow);
  if (!intake.tasks || !intake.tasks.length) addTaskRow();
  $("results-panel").scrollIntoView({ behavior: "smooth", block: "start" });
}

function readIntake() {
  const tasks = [];
  document.querySelectorAll(".task-row").forEach(row => {
    const name = row.querySelector(".t-name").value.trim();
    if (!name) return;
    tasks.push({
      name: name,
      minutes: parseFloat(row.querySelector(".t-min").value) || 10,
      per_week: parseFloat(row.querySelector(".t-per").value) || 10
    });
  });
  return {
    business_name: $("f-name").value.trim(),
    industry: $("f-industry").value,
    employees: parseInt($("f-employees").value) || null,
    hourly_rate: parseFloat($("f-rate").value) || 30,
    description: $("f-description").value,
    operations: $("f-operations").value,
    pain_points: $("f-pain").value,
    software: $("f-software").value,
    tasks: tasks
  };
}

/* ---------- analyze ---------- */
$("intake-form").addEventListener("submit", (ev) => {
  ev.preventDefault();
  fetch("/api/analyze", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify(readIntake())
  }).then(r => r.json()).then(data => {
    assessment = data;
    renderResults();
  });
});

/* ---------- rendering ---------- */
function renderResults() {
  $("empty-state").classList.add("hidden");
  $("results").classList.remove("hidden");
  const a = assessment;
  $("r-title").textContent = "Assessment: " + a.business.name;
  const modeBadge = $("r-mode");
  if (a.mode === "ai") {
    modeBadge.textContent = "Summary worded by the configured AI model. Figures from the rule engine.";
    modeBadge.classList.add("ai");
  } else {
    modeBadge.textContent = "Produced in demo mode (rule based engine, no AI model)";
    modeBadge.classList.remove("ai");
  }
  $("r-summary").textContent = a.summary || "";
  $("c-savings").textContent = money(a.totals.gross_savings);
  $("c-hours").textContent = Math.round(a.totals.saved_hours).toLocaleString("en-US");
  $("c-net").textContent = money(a.totals.net_first_year);
  $("c-count").textContent = a.totals.opportunity_count;
  $("r-disclaimer").textContent = a.disclaimer;

  const qw = $("quick-wins");
  qw.innerHTML = "";
  const quickOpps = a.opportunities.filter(o => a.quick_wins.includes(o.id));
  if (quickOpps.length) {
    quickOpps.forEach(o => {
      const chip = document.createElement("span");
      chip.className = "qw-chip";
      chip.textContent = o.title + " - est. " + money(o.money.gross_savings) + "/yr";
      qw.appendChild(chip);
    });
  } else {
    qw.innerHTML = '<span class="qw-none">No clear quick wins on these assumptions. The roadmap below still applies.</span>';
  }

  renderBarChart(a.opportunities);
  renderOpportunities(a.opportunities);

  const sel = $("wf-select");
  sel.innerHTML = "";
  a.opportunities.forEach(o => {
    const opt = document.createElement("option");
    opt.value = o.id; opt.textContent = o.title;
    sel.appendChild(opt);
  });
  sel.onchange = () => { renderWorkflow(currentOpp()); renderRadar(currentOpp()); };
  if (a.opportunities.length) { renderWorkflow(a.opportunities[0]); renderRadar(a.opportunities[0]); }

  const rm = $("roadmap");
  rm.innerHTML = "";
  a.roadmap.forEach(phase => {
    const div = document.createElement("div");
    div.className = "roadmap-phase";
    div.innerHTML = "<h4></h4><p></p><ul></ul>";
    div.querySelector("h4").textContent = phase.phase;
    div.querySelector("p").textContent = phase.note;
    const ul = div.querySelector("ul");
    phase.items.forEach(t => { const li = document.createElement("li"); li.textContent = t; ul.appendChild(li); });
    rm.appendChild(div);
  });

  initCalculator();
  $("results-panel").scrollIntoView({ behavior: "smooth", block: "start" });
}

function currentOpp() {
  const id = $("wf-select").value;
  return assessment.opportunities.find(o => o.id === id) || assessment.opportunities[0];
}

function renderBarChart(opps) {
  const wrap = $("chart-bars");
  if (!opps.length) { wrap.innerHTML = ""; return; }
  const max = Math.max.apply(null, opps.map(o => o.money.gross_savings).concat([1]));
  const rowH = 30, width = 760, labelW = 300;
  let y = 6, parts = [];
  opps.slice(0, 8).forEach(o => {
    const w = Math.max(4, (o.money.gross_savings / max) * (width - labelW - 110));
    const label = o.title.length > 42 ? o.title.slice(0, 40) + "..." : o.title;
    parts.push('<text class="bar-label" x="0" y="' + (y + 15) + '">' + escapeHtml(label) + "</text>");
    parts.push('<rect x="' + labelW + '" y="' + y + '" width="' + w + '" height="18" rx="4" fill="var(--accent)"></rect>');
    parts.push('<text class="bar-value" x="' + (labelW + w + 8) + '" y="' + (y + 15) + '">' + money(o.money.gross_savings) + "/yr</text>");
    y += rowH;
  });
  wrap.innerHTML = '<svg class="chart-svg" viewBox="0 0 ' + width + " " + y + '">' + parts.join("") + "</svg>";
}

function listHtml(items) {
  return "<ul>" + items.map(i => "<li>" + escapeHtml(i) + "</li>").join("") + "</ul>";
}
function olHtml(items) {
  return "<ol>" + items.map(i => "<li>" + escapeHtml(i) + "</li>").join("") + "</ol>";
}

function renderOpportunities(opps) {
  const list = $("opp-list");
  list.innerHTML = "";
  opps.forEach((o, idx) => {
    const div = document.createElement("div");
    div.className = "opp";
    const payback = o.money.payback_months === null ? "over 12 months" : "about " + o.money.payback_months + " months";
    div.innerHTML =
      '<div class="opp-head"><div><p class="opp-title"></p><span class="opp-cat"></span>' +
      (o.quick_win ? '<span class="tag">Quick win</span>' : "") +
      '</div><div class="score-ring"><div class="score-num">' + o.score + '</div><div class="score-label">Opportunity Score</div></div></div>' +
      '<div class="meter"><div style="width:' + o.score + '%"></div></div>' +
      '<div class="opp-stats">' +
      "<span>Est. savings <b>" + money(o.money.gross_savings) + "/yr</b></span>" +
      "<span>Hours freed <b>" + Math.round(o.money.saved_hours) + "/yr</b></span>" +
      "<span>First year cost <b>" + money(o.money.first_year_cost) + "</b></span>" +
      "<span>ROI <b>" + o.money.roi_pct + "%</b></span>" +
      "<span>Payback <b>" + payback + "</b></span>" +
      "<span>Feasibility <b>" + o.feasibility + "/100</b></span>" +
      "<span>Complexity <b>" + o.complexity + "/5</b></span>" +
      "<span>Risk <b>" + o.risk + "/5</b></span></div>" +
      "<details><summary>Blueprint, tools, risks and assumptions</summary>" +
      '<p class="sub">Step by step implementation plan</p>' + olHtml(o.blueprint) +
      '<p class="sub">Recommended tools</p>' + listHtml(o.tools) +
      '<p class="sub">Recommended models and AI use</p>' + listHtml(o.models) +
      '<p class="sub">Risks</p>' + listHtml(o.risks) +
      '<p class="sub">Human approval requirements</p>' + listHtml(o.approvals) +
      '<p class="sub">Assumptions behind the numbers</p>' + listHtml(o.assumptions) +
      "</details>";
    div.querySelector(".opp-title").textContent = (idx + 1) + ". " + o.title;
    div.querySelector(".opp-cat").textContent = o.category;
    list.appendChild(div);
  });
}

/* ---------- workflow diagram ---------- */
function wrapText(text, maxChars) {
  const words = text.split(" ");
  const lines = [];
  let line = "";
  words.forEach(w => {
    if ((line + " " + w).trim().length > maxChars) { lines.push(line.trim()); line = w; }
    else line += " " + w;
  });
  if (line.trim()) lines.push(line.trim());
  return lines.slice(0, 4);
}

function flowRow(steps, y, proposed) {
  const boxW = 138, gap = 12, startX = 108;
  let parts = [];
  let maxLines = 1;
  const wrapped = steps.map(s => { const w = wrapText(s, 17); maxLines = Math.max(maxLines, w.length); return w; });
  const boxH = 22 + maxLines * 14;
  wrapped.forEach((lines, i) => {
    const x = startX + i * (boxW + gap);
    parts.push('<rect class="' + (proposed ? "wf-box-prop" : "wf-box") + '" x="' + x + '" y="' + y + '" width="' + boxW + '" height="' + boxH + '" rx="8"></rect>');
    lines.forEach((ln, j) => {
      parts.push('<text class="wf-text" x="' + (x + 8) + '" y="' + (y + 20 + j * 14) + '">' + escapeHtml(ln) + "</text>");
    });
    if (i < wrapped.length - 1) {
      parts.push('<line class="wf-arrow" x1="' + (x + boxW + 1) + '" y1="' + (y + boxH / 2) + '" x2="' + (x + boxW + gap - 2) + '" y2="' + (y + boxH / 2) + '"></line>');
    }
  });
  return { svg: parts.join(""), height: boxH };
}

function renderWorkflow(opp) {
  if (!opp) { $("workflow-diagram").innerHTML = ""; return; }
  const steps = Math.max(opp.current_steps.length, opp.proposed_steps.length);
  const width = 108 + steps * 150;
  const now = flowRow(opp.current_steps, 26, false);
  const propY = 26 + now.height + 34;
  const prop = flowRow(opp.proposed_steps, propY, true);
  const height = propY + prop.height + 14;
  $("workflow-diagram").innerHTML =
    '<svg class="wf-svg" viewBox="0 0 ' + width + " " + height + '">' +
    '<defs><marker id="arrowhead" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0,0 L8,3 L0,6 Z" fill="var(--ink-soft)"></path></marker></defs>' +
    '<text class="wf-label" x="0" y="' + (26 + 16) + '">Now</text>' +
    '<text class="wf-label" x="0" y="' + (propY + 16) + '">Proposed</text>' +
    now.svg + prop.svg + "</svg>";
}

/* ---------- radar chart ---------- */
function renderRadar(opp) {
  if (!opp) { $("chart-radar").innerHTML = ""; return; }
  const savingsNorm = Math.min(100, 100 * Math.log10(1 + Math.max(opp.money.gross_savings, 0)) / Math.log10(1 + 100000));
  const paybackScore = opp.money.payback_months === null ? 10 : Math.max(5, 100 - opp.money.payback_months * 6);
  const axes = [
    ["Savings", savingsNorm],
    ["Feasibility", opp.feasibility],
    ["Ease", (6 - opp.complexity) / 5 * 100],
    ["Low risk", (6 - opp.risk) / 5 * 100],
    ["Fast payback", paybackScore]
  ];
  const cx = 170, cy = 150, R = 105;
  const point = (i, frac) => {
    const ang = -Math.PI / 2 + i * 2 * Math.PI / axes.length;
    return [cx + R * frac * Math.cos(ang), cy + R * frac * Math.sin(ang)];
  };
  let parts = [];
  [0.25, 0.5, 0.75, 1].forEach(f => {
    const pts = axes.map((_, i) => point(i, f).join(",")).join(" ");
    parts.push('<polygon class="radar-grid" points="' + pts + '"></polygon>');
  });
  const dataPts = axes.map((a, i) => point(i, a[1] / 100).join(",")).join(" ");
  parts.push('<polygon class="radar-area" points="' + dataPts + '"></polygon>');
  parts.push('<polygon class="radar-line" points="' + dataPts + '"></polygon>');
  axes.forEach((a, i) => {
    const p = point(i, 1.18);
    parts.push('<text class="radar-text" x="' + p[0] + '" y="' + p[1] + '" text-anchor="middle">' + a[0] + " " + Math.round(a[1]) + "</text>");
  });
  $("chart-radar").innerHTML = '<svg class="chart-svg" viewBox="0 0 340 300" style="max-width:340px">' + parts.join("") + "</svg>";
}

/* ---------- ROI calculator ---------- */
function initCalculator() {
  const rate = parseFloat($("f-rate").value) || 30;
  $("calc-rate").value = rate;
  $("calc-rate-val").textContent = "$" + rate;
  ["calc-rate", "calc-share", "calc-impl"].forEach(id => {
    $(id).removeEventListener("input", recalc);
    $(id).addEventListener("input", recalc);
  });
  recalc();
}

function recalc() {
  if (!assessment) return;
  const rate = parseFloat($("calc-rate").value);
  const shareMul = parseFloat($("calc-share").value) / 100;
  const implMul = parseFloat($("calc-impl").value) / 100;
  $("calc-rate-val").textContent = "$" + rate;
  $("calc-share-val").textContent = $("calc-share").value + "%";
  $("calc-impl-val").textContent = $("calc-impl").value + "%";
  let tGross = 0, tCost = 0;
  let rows = "";
  assessment.opportunities.forEach(o => {
    const share = Math.min(0.98, o.automation_share * shareMul);
    const r = computeROI(o.minutes_per_task, o.times_per_week, rate, share, o.impl_cost * implMul, o.monthly_cost);
    const score = opportunityScore(r.gross, o.feasibility, o.complexity, o.risk);
    tGross += r.gross; tCost += r.firstYearCost;
    rows += "<tr><td>" + escapeHtml(o.title) + "</td><td>" + score + "</td><td>" + money(r.gross) +
            "</td><td>" + money(r.firstYearCost) + "</td><td>" + money(r.net) + "</td><td>" +
            (r.payback === null ? "over 12 mo" : r.payback.toFixed(1) + " mo") + "</td></tr>";
  });
  $("calc-savings").textContent = money(tGross);
  $("calc-cost").textContent = money(tCost);
  $("calc-net").textContent = money(tGross - tCost);
  $("calc-table").innerHTML = "<table><tr><th>Opportunity</th><th>Score</th><th>Savings/yr</th><th>Cost, year 1</th><th>Net, year 1</th><th>Payback</th></tr>" + rows + "</table>";
}

/* ---------- report download ---------- */
$("download-report").addEventListener("click", () => {
  if (!assessment) return;
  fetch("/api/report", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ assessment: assessment })
  }).then(r => r.blob()).then(blob => {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "idlepoint-assessment.html";
    a.click();
    URL.revokeObjectURL(url);
  });
});

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

addTaskRow();
