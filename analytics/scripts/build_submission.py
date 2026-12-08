#!/usr/bin/env python3
"""
build_submission.py
Generates the self-contained HTML submission file for Forage Task 3.
Run from the repository root:
    analytics/.venv/bin/python3 analytics/scripts/build_submission.py
"""
import base64, os, sys, csv, sqlite3
from datetime import date

REPO_ROOT    = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHARTS_DIR   = os.path.join(REPO_ROOT, "analytics", "charts")
RESULTS_DIR  = os.path.join(REPO_ROOT, "analytics", "results")
QUERIES_DIR  = os.path.join(REPO_ROOT, "analytics", "queries")
WFRAMES_PATH = os.path.join(REPO_ROOT, "analytics", "wireframes", "wireframes.html")
OUT_PATH     = os.path.expanduser("~/Desktop/shiptivitas-analytics-submission.html")

def b64img(name):
    path = os.path.join(CHARTS_DIR, name)
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

def read_sql(name):
    path = os.path.join(QUERIES_DIR, name)
    with open(path) as f:
        return f.read().strip()

def read_csv(name):
    path = os.path.join(RESULTS_DIR, name)
    with open(path) as f:
        return list(csv.DictReader(f))

def read_comparison():
    rows = read_csv("before_after_comparison.csv")
    return rows[0]

def html_table(rows):
    if not rows: return "<p><em>No data</em></p>"
    cols = list(rows[0].keys())
    th = "".join(f"<th>{c}</th>" for c in cols)
    body = ""
    for row in rows[:20]:
        tds = "".join(f"<td>{row[c]}</td>" for c in cols)
        body += f"<tr>{tds}</tr>"
    more = f"<tr><td colspan='{len(cols)}' style='text-align:center;color:#7F8C8D'>… {len(rows)-20} more rows</td></tr>" if len(rows)>20 else ""
    return f"<table><thead><tr>{th}</tr></thead><tbody>{body}{more}</tbody></table>"

# Extract wireframe body content
def wireframe_body():
    with open(WFRAMES_PATH) as f:
        content = f.read()
    # extract everything inside <body>...</body>
    start = content.find("<body>") + len("<body>")
    end   = content.find("</body>")
    inner = content[start:end].strip()
    # Remove the outer h1 since we have our own
    inner = inner.replace(inner[inner.find("<h1"):inner.find("</h1>")+5], "", 1)
    return inner

cmp   = read_comparison()
img1  = b64img("daily_active_users.png")
img2  = b64img("before_after_comparison.png")
img3  = b64img("card_status_changes.png")
img4  = b64img("monthly_dau_post_release.png")

sql1  = read_sql("daily_active_users.sql")
sql2  = read_sql("before_after_comparison.sql")
sql3  = read_sql("card_status_changes.sql")
sql4  = read_sql("task_completion_analysis.sql")

dau_rows = read_csv("daily_active_users.csv")
sc_rows  = read_csv("card_status_changes.csv")

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Shiptivitas — Task 3 Analytics Submission</title>
<style>
@media print {{
  nav, .toc {{ display:none; }}
  .page-break {{ page-break-before: always; }}
  body {{ font-size: 11pt; }}
}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Segoe UI',Arial,sans-serif;background:#F5F6FA;color:#2C3E50;line-height:1.6}}
a{{color:#2980B9;text-decoration:none}}
a:hover{{text-decoration:underline}}
/* NAV */
nav{{background:#2C3E50;position:sticky;top:0;z-index:100;padding:0 32px;display:flex;align-items:center;gap:0}}
nav .brand{{color:white;font-weight:700;font-size:.95rem;padding:14px 0;margin-right:24px}}
nav .brand span{{color:#E8773B}}
nav a{{color:#BDC3C7;font-size:.8rem;padding:14px 12px;display:block;white-space:nowrap}}
nav a:hover{{color:white;text-decoration:none}}
/* HERO */
.hero{{background:linear-gradient(135deg,#2C3E50 0%,#34495E 100%);color:white;padding:52px 32px 44px;text-align:center}}
.hero h1{{font-size:1.8rem;margin-bottom:8px}}
.hero p{{opacity:.8;font-size:.95rem}}
.hero .meta{{margin-top:16px;display:flex;justify-content:center;gap:24px;flex-wrap:wrap}}
.hero .meta span{{background:rgba(255,255,255,.1);padding:5px 14px;border-radius:14px;font-size:.78rem}}
/* CARDS ROW */
.kpi-row{{display:flex;gap:16px;flex-wrap:wrap;margin:28px 0}}
.kpi{{flex:1;min-width:160px;background:white;border-radius:8px;padding:20px;
       box-shadow:0 1px 4px rgba(0,0,0,.07);text-align:center}}
.kpi .val{{font-size:2rem;font-weight:700;color:#E8773B}}
.kpi .lbl{{font-size:.75rem;color:#7F8C8D;margin-top:4px}}
/* SECTION */
.section{{max-width:1080px;margin:0 auto 40px;padding:0 24px}}
h2{{font-size:1.15rem;font-weight:700;color:#2C3E50;border-left:4px solid #E8773B;
    padding-left:12px;margin:32px 0 14px}}
h3{{font-size:.95rem;font-weight:600;color:#34495E;margin:20px 0 10px}}
p{{margin-bottom:12px;font-size:.9rem}}
ul,ol{{padding-left:20px;margin-bottom:12px;font-size:.9rem}}
li{{margin-bottom:4px}}
/* CHART */
.chart-wrap{{background:white;border-radius:8px;padding:16px;box-shadow:0 1px 4px rgba(0,0,0,.07);margin-bottom:20px;text-align:center}}
.chart-wrap img{{max-width:100%;height:auto;border-radius:4px}}
.chart-caption{{font-size:.75rem;color:#7F8C8D;margin-top:8px}}
/* SQL */
pre{{background:#1E2A38;color:#A8D8A8;padding:18px 20px;border-radius:6px;
     overflow-x:auto;font-size:.78rem;line-height:1.5;margin-bottom:16px}}
/* TABLE */
table{{width:100%;border-collapse:collapse;font-size:.78rem;margin-bottom:16px}}
th{{background:#34495E;color:white;padding:7px 10px;text-align:left}}
td{{padding:6px 10px;border-bottom:1px solid #ECF0F1}}
tr:nth-child(even) td{{background:#F8F9FA}}
/* ALERT / NOTE */
.note{{background:#FFF3CD;border-left:4px solid #F39C12;padding:10px 14px;
       border-radius:0 4px 4px 0;font-size:.82rem;margin-bottom:16px}}
.limitation{{background:#FDEAEA;border-left:4px solid #E74C3C;padding:10px 14px;
             border-radius:0 4px 4px 0;font-size:.82rem;margin-bottom:16px}}
/* FEATURE CARDS */
.feature{{background:white;border-radius:8px;box-shadow:0 1px 4px rgba(0,0,0,.07);
          margin-bottom:24px;overflow:hidden}}
.feature-head{{background:#34495E;color:white;padding:14px 20px}}
.feature-head h3{{font-size:.95rem;margin:0}}
.feature-head p{{font-size:.78rem;opacity:.75;margin:3px 0 0}}
.feature-body{{padding:18px 20px}}
.feature-row{{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:12px}}
.feature-cell{{flex:1;min-width:200px}}
.feature-cell label{{display:block;font-size:.7rem;text-transform:uppercase;letter-spacing:.4px;
                     color:#7F8C8D;margin-bottom:4px}}
.feature-cell p{{font-size:.82rem;margin:0}}
/* PRIORITY TABLE */
.prio-table th{{background:#2C3E50}}
.prio-table td.p1{{color:#E74C3C;font-weight:700}}
.prio-table td.p2{{color:#E67E22;font-weight:700}}
.prio-table td.p3{{color:#27AE60;font-weight:700}}
/* PASS/FAIL */
.pass{{color:#27AE60;font-weight:700}}
.fail{{color:#E74C3C;font-weight:700}}
.blocked{{color:#E67E22;font-weight:700}}
.manual{{color:#2980B9;font-weight:700}}
/* FOOTER */
footer{{background:#2C3E50;color:#BDC3C7;text-align:center;padding:24px;font-size:.78rem;margin-top:40px}}
</style>
</head>
<body>

<!-- NAV -->
<nav>
  <div class="brand">Ship<span>tivitas</span></div>
  <a href="#summary">Summary</a>
  <a href="#data">Data</a>
  <a href="#dau">DAU Analysis</a>
  <a href="#before-after">Before/After</a>
  <a href="#status-changes">Status Changes</a>
  <a href="#sql">SQL Queries</a>
  <a href="#features">Features</a>
  <a href="#wireframes">Wireframes</a>
  <a href="#ac">Acceptance Criteria</a>
</nav>

<!-- HERO -->
<div class="hero">
  <h1>Shiptivitas — Task 3: Product Analytics</h1>
  <p>Kanban Feature Impact Analysis &amp; Evidence-Based Product Recommendations</p>
  <div class="meta">
    <span>Analyst: Arteja Grier</span>
    <span>Feature release: 2018-06-02</span>
    <span>Dataset: 2018-02-03 → 2019-02-01</span>
    <span>Branch: feature/product-analytics</span>
    <span>Submitted: {date.today().isoformat()}</span>
  </div>
</div>

<!-- ══════════ EXECUTIVE SUMMARY ══════════ -->
<div class="section" id="summary">
<h2>Executive Summary</h2>
<p>Following the release of the Kanban Board feature on <strong>2018-06-02</strong>, Shiptivitas experienced a
<strong style="color:#E8773B">+225% increase</strong> in average daily active users — rising from
<strong>3.63 DAU/day</strong> before release to <strong>11.80 DAU/day</strong> after release.
This represents a clear structural shift in platform engagement.</p>

<div class="kpi-row">
  <div class="kpi"><div class="val">3.63</div><div class="lbl">Avg DAU Before<br>(110 days)</div></div>
  <div class="kpi"><div class="val">11.80</div><div class="lbl">Avg DAU After<br>(244 days)</div></div>
  <div class="kpi"><div class="val" style="color:#27AE60">+225%</div><div class="lbl">DAU Change</div></div>
  <div class="kpi"><div class="val">286</div><div class="lbl">Status Changes<br>(post-release)</div></div>
  <div class="kpi"><div class="val" style="color:#E74C3C">29%</div><div class="lbl">Cards Stuck<br>In-Progress</div></div>
</div>

<div class="limitation">
  <strong>Limitation:</strong> The original business hypothesis — "increase tasks marked complete by 15%" —
  <strong>cannot be evaluated</strong> with this dataset. The <code>card_change_history</code> table begins
  on the release date itself (2018-06-02); no pre-release status change baseline exists.
</div>

<p>Three evidence-based feature recommendations are proposed to continue improving DAU and workflow throughput.</p>
</div>

<!-- ══════════ DATABASE / DATA ══════════ -->
<div class="section" id="data">
<h2>Dataset &amp; Database Schema</h2>
<div style="display:flex;gap:24px;flex-wrap:wrap">
<div style="flex:1;min-width:280px">
<h3>Tables</h3>
<table>
<thead><tr><th>Table</th><th>Rows</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>user</code></td><td>100</td><td>Registered accounts</td></tr>
<tr><td><code>login_history</code></td><td>4,060</td><td>Login events (Unix epoch timestamps)</td></tr>
<tr><td><code>card</code></td><td>200</td><td>Kanban cards (current state)</td></tr>
<tr><td><code>card_change_history</code></td><td>486</td><td>Status &amp; priority change events</td></tr>
</tbody>
</table>
</div>
<div style="flex:1;min-width:280px">
<h3>Key Facts</h3>
<table>
<thead><tr><th>Attribute</th><th>Value</th></tr></thead>
<tbody>
<tr><td>Database engine</td><td>SQLite 3</td></tr>
<tr><td>Timestamps</td><td>Unix epoch integers (UTC)</td></tr>
<tr><td>Login date range</td><td>2018-02-03 → 2019-02-01</td></tr>
<tr><td>Status change range</td><td>2018-06-02 → 2019-02-01</td></tr>
<tr><td>Valid status values</td><td>backlog · in-progress · complete</td></tr>
<tr><td>Same-status events</td><td>0 — none exist</td></tr>
<tr><td>Creation events (excluded)</td><td>200 (NULL→backlog)</td></tr>
</tbody>
</table>
</div>
</div>
<div class="note" style="margin-top:16px">
  <strong>Active User Definition:</strong> A user is counted as active on a given day if they appear in
  <code>login_history</code> with a <code>login_timestamp</code> on that calendar date (UTC).
  <code>COUNT(DISTINCT user_id)</code> prevents double-counting multiple logins by the same user.
</div>
</div>

<!-- ══════════ DAU ANALYSIS ══════════ -->
<div class="section" id="dau">
<h2>Daily Active Users — Trend Analysis</h2>
<p>The chart below shows daily active users (distinct logins per day) across the full observation
period. The dashed red line marks the Kanban feature release date.</p>

<div class="chart-wrap">
  <img src="data:image/png;base64,{img1}" alt="Daily Active Users Timeline">
  <div class="chart-caption">Figure 1 — Daily Active Users before and after Kanban release (2018-02-03 to 2019-02-01, UTC)</div>
</div>

<h3>Key Observations</h3>
<ul>
  <li><strong>Before release (Feb–Jun 2018):</strong> DAU was low, typically 1–9 users/day, with occasional spikes up to 10. The platform was in early-stage usage.</li>
  <li><strong>After release (Jun–Feb 2019):</strong> DAU immediately jumped and stabilised in the 8–20 range. Peak was 23 DAU on 2018-08-21.</li>
  <li><strong>Plateau:</strong> Monthly average DAU stabilised at 11–13 from July–November 2018, suggesting organic growth slowed after the initial adoption spike.</li>
  <li><strong>Slight decline:</strong> DAU trended modestly downward from Q4 2018 through January 2019, indicating a re-engagement opportunity.</li>
</ul>

<div class="chart-wrap">
  <img src="data:image/png;base64,{img4}" alt="Monthly DAU Post-Release">
  <div class="chart-caption">Figure 2 — Monthly Average DAU post-release (June 2018 – February 2019)</div>
</div>
</div>

<!-- ══════════ BEFORE / AFTER ══════════ -->
<div class="section" id="before-after">
<h2>Before vs After Feature Release</h2>
<div class="chart-wrap" style="max-width:520px;margin:0 auto 20px">
  <img src="data:image/png;base64,{img2}" alt="Before/After Comparison">
  <div class="chart-caption">Figure 3 — Average DAU before vs after Kanban release</div>
</div>

<table>
<thead><tr><th>Metric</th><th>Value</th></tr></thead>
<tbody>
<tr><td>Average DAU before release</td><td><strong>{cmp['avg_dau_before']}</strong></td></tr>
<tr><td>Average DAU after release</td><td><strong>{cmp['avg_dau_after']}</strong></td></tr>
<tr><td>Absolute difference</td><td><strong>+{cmp['absolute_difference']} DAU/day</strong></td></tr>
<tr><td>Percentage change</td><td><strong style="color:#27AE60">+{cmp['pct_change']}%</strong></td></tr>
<tr><td>Observed days (before)</td><td>{cmp['observed_days_before']}</td></tr>
<tr><td>Observed days (after)</td><td>{cmp['observed_days_after']}</td></tr>
<tr><td>Release day treatment</td><td>Excluded from both periods (2018-06-02)</td></tr>
</tbody>
</table>

<div class="note">
  <strong>Interpretation note:</strong> The 225% figure reflects a genuine structural change in engagement.
  However, the before period (110 days) is shorter than the after period (244 days), and the platform was
  still building its user base. The increase reflects a combination of the feature's utility and normal
  early-stage growth. Correlation with the release date does not prove causation.
</div>
</div>

<!-- ══════════ STATUS CHANGES ══════════ -->
<div class="section" id="status-changes">
<h2>Card Status Changes</h2>
<div class="chart-wrap">
  <img src="data:image/png;base64,{img3}" alt="Card Status Changes">
  <div class="chart-caption">Figure 4 — Daily card status changes by transition type and rolling average (2018-06-02 to 2019-02-01)</div>
</div>

<h3>Status Transition Summary</h3>
<table>
<thead><tr><th>Transition</th><th>Count</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td>backlog → in-progress</td><td>167</td><td>Card picked up for active work</td></tr>
<tr><td>in-progress → complete</td><td>103</td><td>Card successfully completed</td></tr>
<tr><td>in-progress → backlog</td><td>11</td><td>Card deprioritised / moved back</td></tr>
<tr><td>complete → in-progress</td><td>5</td><td>Card reopened</td></tr>
<tr><td><strong>Total actual transitions</strong></td><td><strong>286</strong></td><td></td></tr>
</tbody>
</table>

<h3>Workflow Bottleneck Analysis</h3>
<table>
<thead><tr><th>Issue</th><th>Count</th><th>% of Total Cards</th></tr></thead>
<tbody>
<tr><td>Cards currently stuck in-progress</td><td>58</td><td>29%</td></tr>
<tr><td>Cards never moved from backlog</td><td>38</td><td>19%</td></tr>
<tr><td>Cards completed</td><td>103</td><td>51.5%</td></tr>
<tr><td>Cards reopened</td><td>5</td><td>2.5%</td></tr>
</tbody>
</table>

<div class="note">
  Status changes only begin on 2018-06-02 (release date). The first actual status change was recorded on
  2018-06-28 (26 days after launch). The first completion event was on 2018-09-03 (93 days after launch),
  reflecting the realistic cycle time of freight shipments.
</div>

<h3>Sample Status Change Data (first 20 rows)</h3>
{html_table(sc_rows)}
</div>

<!-- ══════════ SQL QUERIES ══════════ -->
<div class="section" id="sql">
<h2>SQL Queries</h2>
<div class="note">All queries are written in SQLite dialect and execute against <code>shiptivity.db</code>.
Run with: <code>sqlite3 shiptivity.db &lt; analytics/queries/&lt;filename&gt;.sql</code></div>

<h3>Query 1 — Daily Active Users</h3>
<pre>{sql1}</pre>

<h3>Query 2 — Before/After Comparison</h3>
<pre>{sql2}</pre>

<h3>Query 3 — Card Status Changes</h3>
<pre>{sql3}</pre>

<h3>Query 4 — Task Completion Analysis</h3>
<pre>{sql4}</pre>

<h3>Query Results — Before/After Summary</h3>
{html_table([cmp])}

<h3>Daily Active Users Data (sample)</h3>
{html_table(dau_rows)}
</div>

<!-- ══════════ FEATURES ══════════ -->
<div class="section" id="features">
<h2>Three Actionable Product Recommendations</h2>
<p>All recommendations are grounded in quantitative usage data. No customer feedback was available in the repository.</p>

<!-- Feature 1 -->
<div class="feature">
  <div class="feature-head">
    <h3>Feature 1 — Smart Stall Alerts ("Needs Attention" Banner)</h3>
    <p>Priority 1 · Evidence strength: High · Complexity: Medium</p>
  </div>
  <div class="feature-body">
    <div class="feature-row">
      <div class="feature-cell">
        <label>What the Feature Is</label>
        <p>An automatic in-app alert that surfaces cards stuck in <code>in-progress</code> beyond a configurable threshold (default 7 days). Stalled cards are highlighted at the top of the In Progress column with an age badge and a "Needs Attention" banner. No navigation change — lives within the existing board.</p>
      </div>
      <div class="feature-cell">
        <label>Hypothesis</label>
        <p>If users receive automatic stall alerts when a card has been in-progress for &gt;7 days, the percentage of in-progress cards that advance to complete within the next 14 days will increase, and DAU among users with stalled cards will rise due to alert-triggered return visits.</p>
      </div>
    </div>
    <div class="feature-row">
      <div class="feature-cell">
        <label>Expected Impact</label>
        <p><strong>Primary:</strong> Reduce the 58 stuck in-progress cards (29%). A 30% resolution rate = ~17 additional completions. <strong>Secondary:</strong> Increase return-visit DAU among users with stalled work. <strong>Measurement:</strong> Compare in-progress→complete rate and time-to-completion 30 days before vs after launch.</p>
      </div>
      <div class="feature-cell">
        <label>Supporting Evidence</label>
        <ul>
          <li>58/200 cards (29%) currently stuck in-progress</li>
          <li>67-day gap between first in-progress event and first completion</li>
          <li>5 cards reopened after completion — ongoing rework risk</li>
          <li>Near-uniform day-of-week activity — alerts actionable any day</li>
        </ul>
      </div>
    </div>
    <div class="feature-row">
      <div class="feature-cell">
        <label>Success Metrics</label>
        <p>Reduction in median in-progress duration; increase in in-progress→complete rate (baseline: 103/280 ≈ 37%); DAU impact on alert-triggered sessions.</p>
      </div>
      <div class="feature-cell">
        <label>Implementation</label>
        <p>Nightly job querying card_change_history for cards in in-progress for N+ days. No schema changes required. Frontend: "Needs Attention" card highlight + configurable threshold setting.</p>
      </div>
    </div>
  </div>
</div>

<!-- Feature 2 -->
<div class="feature">
  <div class="feature-head">
    <h3>Feature 2 — Daily Digest (Personal Productivity Summary)</h3>
    <p>Priority 2 · Evidence strength: Medium · Complexity: Medium</p>
  </div>
  <div class="feature-body">
    <div class="feature-row">
      <div class="feature-cell">
        <label>What the Feature Is</label>
        <p>A morning email or in-app notification showing each user: completions this week, current in-progress cards with age, top backlog suggestion, and optional team activity summary. A "Open My Board" CTA button drives direct return visits.</p>
      </div>
      <div class="feature-cell">
        <label>Hypothesis</label>
        <p>If users receive a personalised daily digest showing their progress and suggested next action, then daily return visits will increase, raising DAU by at least 10% within 60 days. Users who see their progress summarised are more likely to return to continue work.</p>
      </div>
    </div>
    <div class="feature-row">
      <div class="feature-cell">
        <label>Expected Impact</label>
        <p><strong>Primary:</strong> Increase DAU above its current plateau (11–13 range). <strong>Test:</strong> A/B test — send digest to 50% of users; measure 30-day DAU and card-move rate difference. <strong>Prerequisite:</strong> User→card ownership mapping (new schema field).</p>
      </div>
      <div class="feature-cell">
        <label>Supporting Evidence</label>
        <ul>
          <li>DAU plateau from July 2018 onward — no organic growth mechanism visible</li>
          <li>38 cards (19%) never touched after creation — "here's what's waiting" prompt directly addresses this</li>
          <li>Near-uniform weekend activity — users engage 7 days/week; a morning digest is actionable daily</li>
          <li>103 completions over 8 months = 0.42/day — low throughput for a 100-user platform</li>
        </ul>
      </div>
    </div>
  </div>
</div>

<!-- Feature 3 -->
<div class="feature">
  <div class="feature-head">
    <h3>Feature 3 — Backlog Triage Mode (Priority Scoring &amp; Quick-Archive)</h3>
    <p>Priority 3 · Evidence strength: High · Complexity: Low</p>
  </div>
  <div class="feature-body">
    <div class="feature-row">
      <div class="feature-cell">
        <label>What the Feature Is</label>
        <p>A "Triage Mode" toggle in the backlog column that enables inline priority scoring (High/Med/Low), due date assignment, sortable backlog view, and bulk-archive for stale cards. Archived cards are soft-deleted and restorable.</p>
      </div>
      <div class="feature-cell">
        <label>Hypothesis</label>
        <p>If users can assign priorities and archive irrelevant backlog cards, the signal-to-noise ratio of the backlog will improve, leading to faster card throughput and a measurable reduction in never-touched backlog cards within 30 days of launch.</p>
      </div>
    </div>
    <div class="feature-row">
      <div class="feature-cell">
        <label>Expected Impact</label>
        <p><strong>Primary:</strong> Reduce never-touched backlog cards from 38/200 (19%). <strong>Secondary:</strong> Increase backlog→in-progress transition rate. <strong>Measurement:</strong> Track archive actions per DAU/week (adoption), and backlog→in-progress rate change.</p>
      </div>
      <div class="feature-cell">
        <label>Supporting Evidence</label>
        <ul>
          <li>38 cards (19%) never moved — persistent dead-weight reducing board signal quality</li>
          <li>167 backlog→in-progress transitions out of 200 cards — 83.5% pickup rate is good but the 17.5% gap is addressable</li>
          <li>200 cards created but only 103 completed (51.5%) — triage can improve routing of remaining 97</li>
        </ul>
      </div>
    </div>
  </div>
</div>

<!-- Prioritisation -->
<h3>Feature Prioritisation Matrix</h3>
<table class="prio-table">
<thead><tr><th>Dimension</th><th>Stall Alerts #1</th><th>Daily Digest #2</th><th>Backlog Triage #3</th></tr></thead>
<tbody>
<tr><td>Evidence strength</td><td>High</td><td>Medium</td><td>High</td></tr>
<tr><td>Expected DAU impact</td><td>Medium</td><td>High</td><td>Low–Medium</td></tr>
<tr><td>Engineering complexity</td><td>Medium</td><td>Medium</td><td>Low</td></tr>
<tr><td>Schema changes required</td><td>Minimal</td><td>Moderate</td><td>Minimal</td></tr>
<tr><td>Measurement feasibility</td><td>High</td><td>High</td><td>High</td></tr>
<tr><td><strong>Overall priority</strong></td><td class="p1">1st</td><td class="p2">2nd</td><td class="p3">3rd</td></tr>
</tbody>
</table>
<p><strong>Recommendation:</strong> Start with Stall Alerts — strongest evidence, no schema changes, measurable within 30 days.
Build Daily Digest in parallel (requires ownership model). Ship Backlog Triage immediately after Stall Alerts.</p>
</div>

<!-- ══════════ WIREFRAMES ══════════ -->
<div class="section" id="wireframes">
<h2>Feature Wireframes &amp; User Flows</h2>
<p>Low-fidelity wireframes for all three proposed features. These are product concept sketches, not production UI.</p>
<div style="border:1px solid #BDC3C7;border-radius:8px;overflow:hidden;background:white">

<!-- Wireframe 1 — Stall Alerts -->
<div style="background:#34495E;color:white;padding:14px 20px">
  <strong>Feature 1 — Smart Stall Alerts ("Needs Attention" Banner)</strong>
  <div style="font-size:.8rem;opacity:.75;margin-top:3px">Stalled card highlight + age badge on existing Kanban board</div>
</div>
<div style="padding:20px">
<div style="border:2px solid #BDC3C7;border-radius:6px;overflow:hidden;max-width:720px">
  <div style="background:#2C3E50;color:white;padding:8px 14px;font-size:.8rem;display:flex;gap:12px;align-items:center">
    <span style="width:12px;height:12px;border-radius:50%;background:#E74C3C;display:inline-block"></span>
    <span style="width:12px;height:12px;border-radius:50%;background:#F39C12;display:inline-block"></span>
    <span style="width:12px;height:12px;border-radius:50%;background:#2ECC71;display:inline-block"></span>
    <span style="flex:1;text-align:center;font-weight:600">SHIPTIVITAS — Kanban Board</span>
  </div>
  <div style="display:flex;border-top:1px solid #BDC3C7">
    <div style="flex:1;border-right:1px solid #BDC3C7">
      <div style="background:#ECF0F1;padding:7px 10px;font-size:.72rem;font-weight:700;text-transform:uppercase;border-bottom:1px solid #BDC3C7">BACKLOG <span style="background:#EBF5FB;color:#2980B9;padding:1px 6px;border-radius:8px;font-size:.65rem">8</span></div>
      <div style="padding:8px;background:#FAFAFA;min-height:160px">
        <div style="background:white;border:1px solid #D5DBDB;border-radius:4px;padding:7px 9px;margin-bottom:5px;font-size:.72rem">Carroll, Lindgren<br><small style="color:#95A5A6">Added 3 days ago</small></div>
        <div style="background:white;border:1px solid #D5DBDB;border-radius:4px;padding:7px 9px;margin-bottom:5px;font-size:.72rem">Russel &amp; Wilderman<br><small style="color:#95A5A6">Added 5 days ago</small></div>
      </div>
    </div>
    <div style="flex:1;border-right:1px solid #BDC3C7">
      <div style="background:#ECF0F1;padding:7px 10px;font-size:.72rem;font-weight:700;text-transform:uppercase;border-bottom:1px solid #BDC3C7">IN PROGRESS <span style="background:#FEF5E7;color:#E67E22;padding:1px 6px;border-radius:8px;font-size:.65rem">6</span></div>
      <div style="padding:8px;background:#FAFAFA;min-height:160px">
        <div style="background:#FDEAEA;border:1px solid #E74C3C;border-radius:4px;padding:5px 9px;font-size:.7rem;color:#C0392B;margin-bottom:5px">⚠ 2 cards stalled &gt;7 days</div>
        <div style="background:white;border:1px solid #D5DBDB;border-left:3px solid #E74C3C;border-radius:4px;padding:7px 9px;margin-bottom:5px;font-size:.72rem">Leuschke Group <span style="background:#FDEAEA;color:#E74C3C;padding:1px 6px;border-radius:8px;font-size:.65rem;font-weight:700">12 days</span><br><small style="color:#E74C3C">⚠ Stalled</small></div>
        <div style="background:white;border:1px solid #D5DBDB;border-left:3px solid #E67E22;border-radius:4px;padding:7px 9px;margin-bottom:5px;font-size:.72rem">Jacobson, Mertz <span style="background:#FEF5E7;color:#E67E22;padding:1px 6px;border-radius:8px;font-size:.65rem;font-weight:700">8 days</span></div>
        <div style="background:white;border:1px solid #D5DBDB;border-radius:4px;padding:7px 9px;font-size:.72rem">Mayert-Lesch<br><small style="color:#95A5A6">2 days</small></div>
      </div>
    </div>
    <div style="flex:1">
      <div style="background:#ECF0F1;padding:7px 10px;font-size:.72rem;font-weight:700;text-transform:uppercase;border-bottom:1px solid #BDC3C7">COMPLETE <span style="background:#EAFAF1;color:#27AE60;padding:1px 6px;border-radius:8px;font-size:.65rem">12</span></div>
      <div style="padding:8px;background:#FAFAFA;min-height:160px">
        <div style="background:white;border:1px solid #D5DBDB;border-radius:4px;padding:7px 9px;margin-bottom:5px;font-size:.72rem">Kunde Group<br><small style="color:#27AE60">✓ Completed Jul 7</small></div>
        <div style="background:white;border:1px solid #D5DBDB;border-radius:4px;padding:7px 9px;font-size:.72rem">Luettgen-Kling<br><small style="color:#27AE60">✓ Completed Jul 5</small></div>
      </div>
    </div>
  </div>
</div>
<div style="margin-top:12px;font-size:.75rem;color:#7F8C8D">User flow: Card ages past threshold → stall banner appears → user sees alert → moves card → banner clears</div>
</div>

<!-- Wireframe 2 — Daily Digest -->
<div style="background:#34495E;color:white;padding:14px 20px;border-top:1px solid #BDC3C7">
  <strong>Feature 2 — Daily Digest (Personal Productivity Summary)</strong>
  <div style="font-size:.8rem;opacity:.75;margin-top:3px">Morning email/in-app summary with CTA back to board</div>
</div>
<div style="padding:20px">
<div style="border:2px solid #BDC3C7;border-radius:6px;overflow:hidden;max-width:380px">
  <div style="background:#2C3E50;color:white;padding:10px 14px;font-size:.82rem;font-weight:600">📋 Your Shiptivitas Summary — Thursday Jul 12</div>
  <div style="padding:10px 14px;border-bottom:1px solid #ECF0F1;font-size:.76rem">
    <div style="font-size:.68rem;text-transform:uppercase;color:#7F8C8D;margin-bottom:6px;letter-spacing:.4px">✅ Completed This Week</div>
    <div style="display:flex;gap:8px;align-items:center;margin-bottom:4px"><span style="width:18px;height:18px;border-radius:50%;background:#EAFAF1;color:#27AE60;display:flex;align-items:center;justify-content:center;font-size:.65rem;flex-shrink:0">✓</span>Kunde Group — marked complete Jul 10</div>
    <div style="display:flex;gap:8px;align-items:center"><span style="width:18px;height:18px;border-radius:50%;background:#EAFAF1;color:#27AE60;display:flex;align-items:center;justify-content:center;font-size:.65rem;flex-shrink:0">✓</span>Luettgen-Kling — marked complete Jul 11</div>
  </div>
  <div style="padding:10px 14px;border-bottom:1px solid #ECF0F1;font-size:.76rem">
    <div style="font-size:.68rem;text-transform:uppercase;color:#7F8C8D;margin-bottom:6px;letter-spacing:.4px">⏳ In Progress (3 cards)</div>
    <div style="display:flex;gap:8px;align-items:center;margin-bottom:4px"><span style="width:18px;height:18px;border-radius:50%;background:#FDEAEA;color:#E74C3C;display:flex;align-items:center;justify-content:center;font-size:.65rem;flex-shrink:0">!</span>Leuschke — <strong>12 days</strong></div>
    <div style="display:flex;gap:8px;align-items:center"><span style="width:18px;height:18px;border-radius:50%;background:#EBF5FB;color:#2980B9;display:flex;align-items:center;justify-content:center;font-size:.65rem;flex-shrink:0">→</span>Mayert-Lesch — 2 days</div>
  </div>
  <div style="padding:10px 14px;border-bottom:1px solid #ECF0F1;font-size:.76rem">
    <div style="font-size:.68rem;text-transform:uppercase;color:#7F8C8D;margin-bottom:6px;letter-spacing:.4px">📌 Suggested Next</div>
    Carroll, Lindgren — Priority 1 in backlog
  </div>
  <div style="background:#E8773B;color:white;text-align:center;padding:9px;font-size:.8rem;font-weight:600;cursor:pointer">Open My Board →</div>
</div>
<div style="margin-top:12px;font-size:.75rem;color:#7F8C8D">User flow: 7am nightly job → digest built → notification sent → user reads → clicks CTA → return visit = DAU</div>
</div>

<!-- Wireframe 3 — Triage Mode -->
<div style="background:#34495E;color:white;padding:14px 20px;border-top:1px solid #BDC3C7">
  <strong>Feature 3 — Backlog Triage Mode (Priority Scoring &amp; Quick-Archive)</strong>
  <div style="font-size:.8rem;opacity:.75;margin-top:3px">Inline priority badges, sort controls, and bulk-archive within backlog column</div>
</div>
<div style="padding:20px">
<div style="border:2px solid #BDC3C7;border-radius:6px;overflow:hidden;max-width:380px">
  <div style="background:#2C3E50;color:white;padding:8px 14px;font-size:.8rem;display:flex;align-items:center">
    <span style="font-weight:600;flex:1">BACKLOG <span style="background:#EBF5FB;color:#2980B9;padding:1px 6px;border-radius:8px;font-size:.65rem">8</span></span>
    <span style="background:#E8773B;padding:3px 8px;border-radius:3px;font-size:.68rem;cursor:pointer">⚙ Triage ON</span>
  </div>
  <div style="background:#ECF0F1;padding:7px 10px;display:flex;gap:6px;align-items:center;border-bottom:1px solid #BDC3C7;font-size:.72rem">
    <span>Sort:</span>
    <span style="padding:3px 8px;border-radius:3px;background:#2C3E50;color:white;font-size:.68rem">Priority</span>
    <span style="padding:3px 8px;border-radius:3px;border:1px solid #BDC3C7;background:white;font-size:.68rem">Due Date</span>
    <span style="margin-left:auto;color:#E74C3C;font-size:.68rem">Archive (0)</span>
  </div>
  <div style="padding:8px;background:#FAFAFA">
    <div style="background:white;border:1px solid #D5DBDB;border-left:3px solid #E74C3C;border-radius:4px;padding:7px 9px;margin-bottom:5px;font-size:.72rem;display:flex;align-items:center;gap:6px">
      <span style="width:13px;height:13px;border:2px solid #BDC3C7;border-radius:3px;flex-shrink:0"></span>
      <span style="flex:1">Carroll, Lindgren</span>
      <select style="font-size:.65rem;padding:1px 3px;border:1px solid #BDC3C7;border-radius:3px"><option>🔴 High</option></select>
      <span style="font-size:.65rem;color:#E74C3C;border:1px solid #E74C3C;padding:1px 5px;border-radius:3px">Archive</span>
    </div>
    <div style="background:white;border:1px solid #D5DBDB;border-left:3px solid #F39C12;border-radius:4px;padding:7px 9px;margin-bottom:5px;font-size:.72rem;display:flex;align-items:center;gap:6px">
      <span style="width:13px;height:13px;border:2px solid #BDC3C7;border-radius:3px;flex-shrink:0"></span>
      <span style="flex:1">Russel &amp; Wilderman</span>
      <select style="font-size:.65rem;padding:1px 3px;border:1px solid #BDC3C7;border-radius:3px"><option>🟡 Med</option></select>
      <span style="font-size:.65rem;color:#E74C3C;border:1px solid #E74C3C;padding:1px 5px;border-radius:3px">Archive</span>
    </div>
    <div style="background:white;border:1px solid #D5DBDB;border-radius:4px;padding:7px 9px;font-size:.72rem;display:flex;align-items:center;gap:6px;opacity:.45">
      <span style="width:13px;height:13px;border:2px solid #ccc;border-radius:3px;background:#F0F0F0;flex-shrink:0"></span>
      <span style="flex:1;text-decoration:line-through;color:#95A5A6">Waelchi-Haag</span>
      <span style="font-size:.65rem;color:#27AE60">Restore</span>
    </div>
  </div>
</div>
<div style="margin-top:12px;font-size:.75rem;color:#7F8C8D">User flow: Enable Triage → sort by priority → assign labels → archive stale cards → cleaner backlog</div>
</div>

</div><!-- end wireframes container -->
</div><!-- end wireframes section -->

<!-- ══════════ METHODOLOGY ══════════ -->
<div class="section">
<h2>Methodology &amp; Data Limitations</h2>
<h3>Methodology</h3>
<ul>
  <li><strong>DAU definition:</strong> COUNT(DISTINCT user_id) per calendar date (UTC) from login_history</li>
  <li><strong>Release day exclusion:</strong> 2018-06-02 excluded from both before and after periods</li>
  <li><strong>Status change filtering:</strong> Only rows where oldStatus IS NOT NULL AND != '' are counted (excludes 200 creation events)</li>
  <li><strong>Zero-denominator protection:</strong> CASE WHEN guard in all percentage calculations</li>
  <li><strong>Reproducibility:</strong> All results generated from executable SQL against unmodified shiptivity.db</li>
</ul>
<h3>Limitations</h3>
<ul>
  <li>No pre-release status change data — 15% completion hypothesis cannot be evaluated</li>
  <li>No customer feedback, support tickets, or qualitative data in repository</li>
  <li>No user→card ownership mapping — cannot personalise card-level analysis</li>
  <li>Unequal observation windows (110 days before vs 244 days after)</li>
  <li>No session duration data — engagement depth unmeasurable</li>
  <li>Correlation ≠ causation: DAU increase post-launch reflects combined effect of feature and organic user growth</li>
</ul>
</div>

<!-- ══════════ ACCEPTANCE CRITERIA ══════════ -->
<div class="section" id="ac">
<h2>Acceptance Criteria Matrix</h2>
<table>
<thead><tr><th>Requirement</th><th>Status</th><th>Verification</th></tr></thead>
<tbody>
<tr><td>Daily active user analysis</td><td class="pass">PASS</td><td>daily_active_users.sql, Figure 1 &amp; 2</td></tr>
<tr><td>Before-and-after DAU graph</td><td class="pass">PASS</td><td>Figure 3 (before_after_comparison.png)</td></tr>
<tr><td>Daily status changes by card graph</td><td class="pass">PASS</td><td>Figure 4 (card_status_changes.png)</td></tr>
<tr><td>Executable SQL queries uploaded</td><td class="pass">PASS</td><td>4 .sql files in analytics/queries/; answer.sql updated</td></tr>
<tr><td>Three actionable feature ideas</td><td class="pass">PASS</td><td>Stall Alerts, Daily Digest, Backlog Triage</td></tr>
<tr><td>Hypothesis for each feature</td><td class="pass">PASS</td><td>Detailed in Feature Recommendations section</td></tr>
<tr><td>Expected impact for each feature</td><td class="pass">PASS</td><td>With specific metrics and measurement approach</td></tr>
<tr><td>Feature explanation for each idea</td><td class="pass">PASS</td><td>Mechanism, user flow, implementation notes</td></tr>
<tr><td>Evidence-based recommendations</td><td class="pass">PASS</td><td>All features cite specific SQL result data</td></tr>
<tr><td>Optional wireframes</td><td class="pass">PASS</td><td>All 3 features wireframed (above + wireframes.html)</td></tr>
<tr><td>Automated validation (48 tests)</td><td class="pass">PASS</td><td>48/48 passed — analytics/.venv/bin/python3 -m pytest</td></tr>
<tr><td>GitHub Actions CI</td><td class="manual">MANUAL VERIFY</td><td>.github/workflows/ci.yml created; verify after push</td></tr>
<tr><td>Git feature branch</td><td class="pass">PASS</td><td>feature/product-analytics</td></tr>
<tr><td>Final submission file</td><td class="pass">PASS</td><td>This file + .ipynb + .patch on Desktop</td></tr>
</tbody>
</table>
</div>

<!-- ══════════ FOOTER ══════════ -->
<footer>
  <p>Shiptivitas Task 3 — Start Up Y / Y Combinator Software Engineering Virtual Job Simulation (Forage)</p>
  <p style="margin-top:6px">Analyst: Arteja Grier · Branch: feature/product-analytics · Analysis date: {date.today().isoformat()}</p>
  <p style="margin-top:6px;opacity:.6">All charts and data generated from shiptivity.db using SQLite + Python. No data fabricated.</p>
</footer>

</body>
</html>"""

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(HTML)

size_kb = os.path.getsize(OUT_PATH) // 1024
print(f"HTML submission saved: {OUT_PATH} ({size_kb} KB)")
