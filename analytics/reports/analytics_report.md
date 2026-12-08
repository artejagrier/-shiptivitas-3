# Shiptivitas Analytics Report — Kanban Feature Impact Analysis

**Assignment:** Start Up Y Software Engineering Virtual Job Simulation (Forage / Y Combinator)  
**Task:** Module 3 — Analyze the latest feature release  
**Feature analysed:** Kanban Board (released 2018-06-02)  
**Analysis date:** 2026-12-09  
**Analyst:** Arteja Grier  
**Branch:** `feature/product-analytics`

---

## 1. Executive Summary

The Kanban Board feature released on **2018-06-02** was associated with a **225% increase in average daily active users** — from 3.63 DAU/day before release to 11.80 DAU/day after release. This is a substantial engagement improvement, though the before period (110 days) is shorter and less densely populated than the after period (244 days), which should be noted when interpreting the magnitude.

The original business hypothesis — that the feature would increase tasks marked complete by 15% — **cannot be verified** because the database does not contain pre-release status change records. The Kanban system was itself the mechanism for recording status changes, so no baseline exists.

Post-release analysis reveals **58 of 200 cards (29%) are stuck in `in-progress`** and **38 cards (19%) have never been moved from backlog**, indicating workflow bottlenecks that represent the primary opportunity for follow-on feature investment.

Three evidence-based feature recommendations are provided in the accompanying `feature_recommendations.md` document.

---

## 2. Business Objective

> "We want to generate a few key ideas to move us on one of our core metrics: daily active users."
> — Shiptivitas README (Task 3)

The Kanban Board feature's impact on DAU was to be assessed, and actionable ideas for further improvement were to be identified.

---

## 3. Dataset Description

| Attribute              | Value                               |
|------------------------|-------------------------------------|
| Database               | SQLite 3 (`shiptivity.db`)          |
| Total users            | 100                                 |
| Total login events     | 4,060                               |
| Login date range       | 2018-02-03 – 2019-02-01             |
| Total cards            | 200                                 |
| Total status changes   | 286 (excluding 200 creation events) |
| Status change range    | 2018-06-02 – 2019-02-01             |
| Feature release date   | 2018-06-02                          |

---

## 4. Database Schema

```
user                       login_history
─────────────────          ───────────────────────────
id          INTEGER PK     id                INTEGER PK
firstname   TEXT           user_id           INTEGER → user.id
lastname    TEXT           login_timestamp   INTEGER (Unix epoch)

card                       card_change_history
─────────────────          ───────────────────────────────
id          INTEGER PK     id           INTEGER (not enforced)
name        TEXT           cardID       INTEGER → card.id
status      TEXT           oldStatus    TEXT NULLABLE
priority    INTEGER        newStatus    TEXT
                           oldPriority  INTEGER
                           newPriority  INTEGER
                           timestamp    INTEGER (Unix epoch)
```

See `analytics/reports/data_dictionary.md` for full column-level documentation.

---

## 5. Data Validation Methodology

| Check                               | Method                          | Result                          |
|-------------------------------------|---------------------------------|---------------------------------|
| Duplicate date-user combinations    | COUNT vs COUNT DISTINCT         | Mitigated by DISTINCT in queries|
| NULL user_id in login_history        | SQL IS NULL check               | None found                      |
| Invalid status values               | DISTINCT newStatus enumeration  | All valid (backlog/in-progress/complete)|
| Same-status change events           | WHERE oldStatus = newStatus     | 0 records — none exist          |
| Creation events vs status changes   | WHERE oldStatus IS NULL         | 200 creation events excluded    |
| Timestamps out of expected range    | MIN/MAX datetime conversion     | All within 2018–2019 window     |
| Zero denominator in pct calculation | CASE WHEN guard                 | Protected in all queries        |

**Key data limitation:** No pre-release status change data exists. `card_change_history` begins on the feature release date itself, making before/after completion analysis impossible.

---

## 6. Daily Active Users Findings

**Definition:** A user is active on a day if they appear in `login_history` with a `login_timestamp` on that calendar date (UTC).

| Metric                        | Value                                      |
|-------------------------------|--------------------------------------------|
| Observation period            | 2018-02-03 to 2019-02-01 (363 days total)  |
| Days with recorded activity   | 355 days                                   |
| Total login events            | 4,060                                      |
| Total distinct users          | 100                                        |
| Peak DAU (single day)         | 23 (2018-08-21)                            |
| Minimum DAU (single day)      | 1 (early February 2018)                    |

The trend shows a clear structural break at the release date. Before release, DAU rarely exceeded 10. After release, DAU consistently exceeded 10 and regularly reached 12–20.

See `analytics/charts/daily_active_users.png`.

---

## 7. Before-and-After Comparison

**Release date:** 2018-06-02 (excluded from both periods)  
**Before period:** 2018-02-03 – 2018-06-01 (110 observed days)  
**After period:** 2018-06-03 – 2019-02-01 (244 observed days)

| Metric                          | Value                 |
|---------------------------------|-----------------------|
| Average DAU before release      | **3.63 users/day**    |
| Average DAU after release       | **11.80 users/day**   |
| Absolute change                 | **+8.17 users/day**   |
| Percentage change               | **+225.29%**          |
| Observed days before            | 110                   |
| Observed days after             | 244                   |

**Interpretation:**  
The 225% figure is large and should be interpreted carefully. The before period covers approximately 4 months of early-stage usage; the platform was likely still building its user base. The after period is more than twice as long. The increase almost certainly reflects a combination of the Kanban feature's utility and normal user growth, not the feature alone.

**What we can confidently state:** The Kanban feature did not harm engagement. The number of active users on the platform more than tripled in the period following its release.

See `analytics/charts/before_after_comparison.png`.

---

## 8. Card Status Change Findings

| Metric                              | Value |
|-------------------------------------|-------|
| Total status changes (actual)       | 286   |
| Cards moved to in-progress          | 167   |
| Cards completed (in-progress→complete)| 103 |
| Cards moved back (in-progress→backlog)| 11  |
| Cards reopened (complete→in-progress)|  5  |
| Cards never moved from backlog      | 38 (19%) |
| Cards currently stuck in-progress   | 58 (29%) |

**Timeline:** Status changes began on 2018-06-28 (26 days after launch). Completions did not begin until 2018-09-03 (93 days after launch). This lag is consistent with a workflow that takes weeks to progress from creation to completion.

Status change volume increased over time, particularly from November 2018 through January 2019, suggesting the user base was becoming more engaged with the workflow tool over time.

See `analytics/charts/card_status_changes.png`.

---

## 9. Task Completion Analysis

**Can the 15% completion target be evaluated?** **No.**

The original hypothesis was:
> "The Kanban feature would increase the number of tasks marked as complete by 15%."

There are **zero** completion events before 2018-06-02 in the database. Because the Kanban feature was the system for recording status changes, no pre-release baseline exists. The 15% target cannot be compared against measured data.

**What we can measure (post-release only):**

| Period                          | Days with completions | Avg completions/day |
|---------------------------------|-----------------------|---------------------|
| Full post-release               | 56 of 243 days        | 1.84                |
| Early (Jun–Aug 2018)            | 0                     | —                   |
| Late (Sep 2018–Feb 2019)        | 56                    | 1.84                |

Cards moved to `complete` only began accumulating from September 2018, as the first cohort of `in-progress` cards reached completion after weeks of work.

---

## 10. Customer Feedback Findings

No customer feedback or support ticket data was provided in the repository. See `analytics/reports/customer_feedback_analysis.md` for a full analysis of quantitative behavioural signals used as proxies.

---

## 11. Three Feature Recommendations

Detailed descriptions, hypotheses, expected impacts, and implementation considerations are in `analytics/reports/feature_recommendations.md`.

| Priority | Feature Name                    | Key Evidence                            |
|----------|---------------------------------|-----------------------------------------|
| 1st      | Smart Stall Alerts              | 58 stuck in-progress cards (29%)        |
| 2nd      | Daily Digest                    | DAU plateau; 38 never-touched cards     |
| 3rd      | Backlog Triage Mode             | 19% of cards abandoned in backlog       |

---

## 12. Product Prioritization

**Recommended first feature:** Smart Stall Alerts.  
**Rationale:** Strongest evidence (58 stalled cards, 67-day completion gap), minimal schema changes, measurable within 30 days, and directly addresses the most visible workflow failure in the data.

---

## 13. Limitations

| Limitation                                        | Impact                                      |
|---------------------------------------------------|---------------------------------------------|
| No pre-release status change data                 | 15% completion hypothesis unverifiable      |
| No customer feedback or support tickets           | Recommendations rely solely on behavioural data |
| No user→card ownership mapping                   | Cannot attribute cards to individual users  |
| No session duration data                         | Engagement depth unmeasurable               |
| Unequal before/after observation windows         | 110 vs 244 days; average normalises but context matters |
| No geographic, role, or segment data             | Cannot personalise analysis                 |
| Correlation ≠ causation                          | DAU increase post-launch reflects combined effect of feature + organic growth |

---

## 14. Conclusion

The Kanban Board feature is associated with a dramatic increase in daily active users (3.63 → 11.80, +225%). The platform now has a stable and engaged user base. The primary opportunity for further improvement lies in reducing workflow stalls: 29% of cards are stuck in `in-progress` and 19% were never touched. Features that alert users to stalled work, encourage return visits through personalised summaries, and help users triage their backlog are the most evidence-supported next investments.
