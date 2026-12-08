# Feature Recommendations — Shiptivitas Task 3

**Analysis date:** 2026-12-09  
**Data period:** 2018-02-03 to 2019-02-01  
**Feature release date:** 2018-06-02 (Kanban Board)  
**Analyst:** Arteja Grier

---

## Feature Recommendation 1

### Feature Name: Smart Stall Alerts — Automatic "Stuck Card" Notifications

### Hypothesis

If users receive an automatic notification when a card has remained in `in-progress` status beyond a configurable threshold (e.g., 7 days), then the percentage of `in-progress` cards that advance to `complete` within the next 14 days will increase. Users who act on stall alerts will also show higher return visit rates, increasing daily active users.

### Expected Impact

**Primary metric:** Reduction in `in-progress` cards that never reach `complete`  
**Secondary metric:** Increase in DAU among users with stalled cards  

Baseline: 58 of 200 cards (29%) are currently stuck in `in-progress`. Even a 30% improvement in stall resolution would result in ~17 additional completions — a meaningful improvement in freight throughput.

The 15% task-completion hypothesis from the original Kanban launch **cannot be re-measured with available data** (no pre-release baseline exists). This feature creates the conditions for measuring that hypothesis going forward.

### What the Feature Is

A configurable stall detection system that:
1. Monitors how long each card has been in `in-progress` status
2. Sends an in-app or email notification to the card's owner after a configurable threshold (default: 7 days)
3. Surfaces stalled cards in a "Needs Attention" section at the top of the Kanban board
4. Optionally allows users to set a custom deadline per card

The feature does not force any action — it surfaces information that helps users prioritise.

### Supporting Evidence

- **58/200 cards (29%) currently in-progress** — unusually high proportion suggests stalling is a real problem, not an edge case
- **67-day gap** between first `in-progress` event (2018-06-28) and first completion (2018-09-03) — early adopters moved cards to in-progress but nothing completed for over two months
- **5 reopened completions** — suggests occasional rework, reinforcing that in-progress cards carry ongoing risk
- **Uniform day-of-week activity** — users check the app every day of the week, making notifications actionable on any day

### Success Metrics

- Reduction in median time from `in-progress` to `complete` or `backlog` (measured as days between transitions)
- Increase in `in-progress → complete` rate (currently 103/280 ≈ 37% of all in-progress moves)
- Day-over-day DAU impact on notification-triggered sessions

### Implementation Considerations

**Complexity:** Medium  
**Backend:** Add a nightly job that queries `card_change_history` for cards in `in-progress` for N+ days. Requires a notification delivery mechanism (email or push).  
**Frontend:** Add "Needs Attention" card highlight and user-configurable deadline field.  
**Data requirement:** No schema changes required; threshold config can be stored in a new `user_settings` table.

---

## Feature Recommendation 2

### Feature Name: Daily Digest — Personal Productivity Summary

### Hypothesis

If users receive a daily email or in-app summary showing their personal card activity (cards completed, cards still in-progress, next priority in backlog), then daily return visits will increase, raising DAU by at least 10% within 60 days of launch. Users who see their progress summarised are more likely to return to continue work.

### Expected Impact

**Primary metric:** Daily Active Users (DAU)  
**Secondary metric:** Cards moved per active user per day  

Post-release DAU averaged 11.80/day but showed no sustained upward trend after the initial June–August spike. A re-engagement driver is needed to push DAU above its current plateau (12–14 range). A daily digest targets inactive users who have cards in flight but have stopped checking the board regularly.

**Proposed A/B test:** Send digest to 50% of users. Measure 30-day DAU and card-move rate difference between digest and no-digest cohorts.

### What the Feature Is

A daily summary notification (email or in-app) that shows each user:
1. **Their completed cards** this week (celebratory/motivating)
2. **Cards currently in-progress** with days elapsed
3. **Top item in their backlog** as a suggested next action
4. **Team activity** (optional): how many cards the whole team completed today

The summary is generated automatically from existing `card_change_history` and `card` data. No new data collection is required.

### Supporting Evidence

- **DAU plateau:** Monthly average DAU was remarkably stable at 11–13 from July 2018 through November 2018, then declined slightly. No organic growth mechanism is apparent.
- **38 cards never moved from backlog** — users created these cards and never returned to action them. A "here's what's waiting for you" prompt directly addresses this.
- **103 completions over ~8 months** ≈ 0.42 completions per day — a low throughput for a 100-user platform. Increased awareness could raise this.
- **Weekend usage is nearly as high as weekdays** — users are willing to engage outside business hours; a morning digest would reach them on any day.

### Success Metrics

- DAU 30 days post-launch vs 30-day baseline
- Weekly Active Users (WAU) change
- Card completion rate (completions per active user per day) before vs after digest launch
- Email open rate / in-app digest interaction rate

### Implementation Considerations

**Complexity:** Low–Medium  
**Backend:** Scheduled query at 07:00 user-local-time against `card_change_history` and `card`. Personalisation requires associating cards with users (requires a new `card.owner_id` column or a card-assignment table — schema addition needed).  
**Frontend:** Digest email template + in-app notification centre.  
**Dependency:** Currently no user→card ownership mapping exists in the schema. This is the primary implementation prerequisite.

---

## Feature Recommendation 3

### Feature Name: Backlog Triage Mode — Priority Scoring and Quick-Archive

### Hypothesis

If users can assign a priority score or expected completion date to backlog cards, and can quickly archive or dismiss cards they no longer intend to work on, then the signal-to-noise ratio of the backlog will improve, leading to faster card throughput and a measurable reduction in stalled-in-backlog cards. This will also improve the quality of the DAU metric (active users doing meaningful work, not just reviewing a cluttered list).

### Expected Impact

**Primary metric:** Reduction in "never-touched" backlog cards (currently 38/200 = 19%)  
**Secondary metric:** Increase in `backlog → in-progress` transition rate  

Currently 167 of 200 cards (83.5%) have been picked up from backlog at least once. The remaining 19% represents friction — either forgotten cards or cards that became irrelevant. Quick-archiving removes clutter. Priority scoring guides which card to pick up next, reducing decision paralysis.

### What the Feature Is

A "Triage Mode" for the backlog column that allows users to:
1. **Assign priority** (High / Medium / Low) with a single click per card
2. **Set a due date** for time-sensitive shipments
3. **Archive stale cards** (move to a hidden "Archived" state) with a swipe or bulk action
4. **Sort backlog** by priority or due date instead of default creation order

Archived cards are soft-deleted (a new status value `archived` or a boolean flag in the `card` table) and can be restored.

### Supporting Evidence

- **38 cards (19%) never moved** — a persistent dead-weight in the backlog that creates visual clutter and may obscure high-priority items
- **167 backlog→in-progress transitions** vs **200 cards** — 83.5% pickup rate is reasonable, but the 17.5% gap represents cards that were created and abandoned
- **Card throughput gap:** 200 cards created, only 103 completed (51.5%) — triage can improve routing of the remaining 97
- **DAU plateau** — users with a cluttered, low-signal backlog have less reason to visit; a cleaner workspace increases the value proposition of opening the app

### Success Metrics

- Percentage of "never-touched" backlog cards reduced within 30 days of triage feature launch
- `backlog → in-progress` transition rate before vs after launch
- Number of archive actions per DAU per week (adoption indicator)
- Overall card completion rate change

### Implementation Considerations

**Complexity:** Low  
**Backend:** Add `priority` classification and `archived_at` timestamp columns to `card` table. Minimal query changes.  
**Frontend:** Priority badge UI on card, sort controls in backlog column, bulk-select for archiving.  
**Risk:** None — archived cards are reversible; no data is deleted.

---

## Prioritisation Matrix

| Dimension                    | Stall Alerts (#1) | Daily Digest (#2) | Backlog Triage (#3) |
|------------------------------|:-----------------:|:-----------------:|:-------------------:|
| Evidence strength            | High              | Medium            | High                |
| Expected DAU impact          | Medium            | High              | Low–Medium          |
| Engineering complexity       | Medium            | Medium            | Low                 |
| Schema changes required      | Minimal           | Moderate          | Minimal             |
| Measurement feasibility      | High              | High              | High                |
| **Overall priority**         | **1st**           | **2nd**           | **3rd**             |

### Recommendation

**Start with Stall Alerts (#1).**

The evidence is strongest (58 stuck cards, 67-day completion gap) and the implementation does not require schema changes. It directly addresses the most visible product gap: cards entering the system and never resolving. It is also measurable within 30 days.

The Daily Digest (#2) has the highest DAU potential but requires the new user→card ownership association before personalisation is possible. It should be designed in parallel with Stall Alerts and launched once the ownership model is in place.

Backlog Triage (#3) is the simplest to build and directly removes friction, but its DAU impact is indirect. It is a good candidate for a sprint immediately following Stall Alerts.
