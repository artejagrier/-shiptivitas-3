# Customer Feedback and Support Ticket Analysis

## Availability Assessment

The `shiptivity.db` database and repository contain **no customer feedback records, support ticket tables, or qualitative survey data**. The repository includes only:

- `user` — user accounts
- `login_history` — login events
- `card` — card current state
- `card_change_history` — card status transitions

No feedback, complaint, NPS, or support ticket dataset was provided in the repository.

**This is documented as a data limitation.** Product recommendations in this analysis are therefore derived entirely from quantitative usage patterns.

---

## Themes Derivable from Quantitative Evidence

Although direct customer quotes are unavailable, the usage data reveals behavioural signals that are consistent with common product friction patterns. These signals are treated as proxies for user experience issues.

---

### Theme 1 — Workflow Stalls: Cards Stuck In-Progress

**Supporting data:**
- 58 of 200 cards (29%) are currently in `in-progress` status
- Only 103 cards have ever transitioned to `complete`
- Cards moved to `in-progress` began appearing from 2018-06-28, but completions did not begin until 2018-09-03 — a ~67-day gap before the first completion

**Interpretation:**  
A substantial portion of cards enter the work pipeline and do not progress. This may indicate that users lack reminders, deadlines, or visibility into stalled work. In a shipping context, an in-progress card that never completes represents an unresolved freight order — a high-stakes outcome.

**Potential product opportunity:** Task reminder or "stuck card" alert system.

---

### Theme 2 — Backlog Abandonment: Cards Never Touched

**Supporting data:**
- 38 of 200 cards (19%) have never been moved from `backlog`
- These cards received no status changes after initial creation

**Interpretation:**  
Nearly one in five cards was created and never actioned. This could reflect: data entry without follow-through, forgotten items, or no clear ownership. Users may benefit from a priority-flagging or backlog-triage feature.

**Potential product opportunity:** Backlog prioritisation or "overdue backlog" flag.

---

### Theme 3 — Low Engagement Persistence After Initial Spike

**Supporting data:**
- DAU spiked strongly in June–July 2018 immediately post-launch (peak: 23 DAU on 2018-08-21)
- Monthly average DAU stabilised between 11–13 from July–November 2018
- DAU trended slightly downward from Q4 2018 through January 2019 (10–12 DAU/day)

**Interpretation:**  
The launch drove initial adoption, but the product did not sustain engagement growth. This is a common retention problem. Users who established workflows continued using the product, but no strong re-engagement mechanism is visible in the data.

**Potential product opportunity:** Engagement nudges, activity summaries, or productivity dashboards that give users a reason to return daily.

---

### Theme 4 — Card Reopen Rate (Small Signal)

**Supporting data:**
- 5 cards were moved from `complete` back to `in-progress`

**Interpretation:**  
A small number of completions were reversed. While the absolute number is low (5 of 103 completions = 4.9%), in a freight management context, a "reopened" card may represent a failed delivery or changed shipment. No customer context exists to confirm this interpretation.

---

### Theme 5 — Uniform Day-of-Week Activity

**Supporting data:**
- Login activity is nearly uniform across all 7 days of the week (Sunday–Saturday)
- Saturday shows slightly lower activity (~13.7 avg logins vs ~15.0 on weekdays)

**Interpretation:**  
Users engage with Shiptivitas on weekends nearly as often as weekdays, suggesting freight management is not a purely 9–5 activity. This supports the case for notification features that work outside business hours.

---

## Summary of Limitations

| Limitation | Impact |
|------------|--------|
| No customer feedback records in repository | Cannot cite user-reported pain points |
| No support ticket table | Cannot quantify issue frequency |
| No NPS or survey data | Cannot measure satisfaction |
| No feature request log | Cannot rank demanded features |
| No session duration data | Cannot measure engagement depth |
| No user role/segment data | Cannot differentiate power users from occasional users |

All three feature recommendations are grounded in quantitative behavioural signals from the available dataset. Any reference to user intent or experience is an inference, not a measured fact.
