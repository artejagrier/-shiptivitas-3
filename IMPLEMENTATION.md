# Implementation Guide — Shiptivitas Task 3 Analytics

## Overview

This document describes the analytics pipeline added for Task 3 of the Start Up Y / Forage simulation: analyzing usage data following the Kanban Board feature release on 2018-06-02.

---

## Repository Architecture

```
shiptivity.db                 ← Source dataset (SQLite, read-only)
shiptivity.dump               ← DB restore backup
answer.sql                    ← Original task answer file (edited with SQL queries)

analytics/
├── queries/                  ← Executable SQL files (SQLite dialect)
│   ├── daily_active_users.sql
│   ├── before_after_comparison.sql
│   ├── card_status_changes.sql
│   ├── task_completion_analysis.sql
│   └── engagement_insights.sql
├── results/                  ← CSV exports from SQL queries
│   ├── daily_active_users.csv
│   ├── before_after_comparison.csv
│   ├── card_status_changes.csv
│   └── task_completion_analysis.csv
├── charts/                   ← Generated PNG charts
│   ├── daily_active_users.png
│   ├── before_after_comparison.png
│   ├── card_status_changes.png
│   └── monthly_dau_post_release.png
├── reports/                  ← Markdown documentation
│   ├── analytics_report.md
│   ├── feature_recommendations.md
│   ├── customer_feedback_analysis.md
│   └── data_dictionary.md
├── wireframes/               ← Feature wireframes (HTML)
│   └── wireframes.html
├── scripts/                  ← Automation scripts
│   └── generate_charts.py
├── tests/                    ← Automated validation
│   └── test_analytics.py
├── submission/               ← Final submission files
└── .venv/                    ← Python virtual environment (gitignored)

.github/workflows/ci.yml      ← GitHub Actions workflow
IMPLEMENTATION.md             ← This file
```

---

## Prerequisites

- **SQLite 3** — pre-installed on macOS. Verify: `sqlite3 --version`
- **Python 3.9+** — pre-installed on macOS. Verify: `python3 --version`

---

## Setup

Create the Python virtual environment (one-time):

```bash
python3 -m venv analytics/.venv
analytics/.venv/bin/pip install matplotlib pandas pytest
```

---

## Running SQL Queries

Execute any query against the database:

```bash
sqlite3 shiptivity.db < analytics/queries/daily_active_users.sql
```

Export results to CSV:

```bash
sqlite3 -csv -header shiptivity.db < analytics/queries/daily_active_users.sql > analytics/results/daily_active_users.csv
sqlite3 -csv -header shiptivity.db < analytics/queries/before_after_comparison.sql > analytics/results/before_after_comparison.csv
sqlite3 -csv -header shiptivity.db < analytics/queries/card_status_changes.sql > analytics/results/card_status_changes.csv
sqlite3 -csv -header shiptivity.db < analytics/queries/task_completion_analysis.sql > analytics/results/task_completion_analysis.csv
```

---

## Generating Charts

```bash
analytics/.venv/bin/python3 analytics/scripts/generate_charts.py
```

Charts are saved to `analytics/charts/`.

---

## Running Tests

```bash
analytics/.venv/bin/python3 -m pytest analytics/tests/test_analytics.py -v
```

Expected: 45 passed, 3 skipped (skipped tests run after reports are generated).

After reports are generated, all 48 tests should pass:

```bash
analytics/.venv/bin/python3 -m pytest analytics/tests/test_analytics.py -v
```

---

## Restoring the Database

If the database is ever modified accidentally, restore it:

```bash
sqlite3 shiptivity_restored.db < shiptivity.dump
```

The original `shiptivity.db` is preserved as-is; no analytics query modifies it.

---

## CI Configuration

The GitHub Actions workflow at `.github/workflows/ci.yml` runs on every push to `feature/product-analytics` and `master`. It:

1. Checks out the repository
2. Installs Python dependencies
3. Verifies the database schema
4. Executes all SQL queries
5. Validates CSV outputs
6. Generates all charts
7. Runs the full test suite
8. Counts feature recommendations (must equal 3)
9. Uploads all analytics outputs as a workflow artifact (retained 30 days)

---

## Submission Files

The primary Forage submission file is an HTML report at:

```
~/Desktop/shiptivitas-analytics-submission.html
```

This file is self-contained (no external dependencies) and works offline.

A secondary Jupyter Notebook submission is at:

```
~/Desktop/shiptivitas-analytics-submission.ipynb
```

A Git patch backup is at:

```
~/Desktop/shiptivitas-analytics.patch
```

---

## Key Findings Summary

| Metric                          | Value                 |
|---------------------------------|-----------------------|
| Feature release date            | 2018-06-02            |
| Average DAU before release      | 3.63 users/day        |
| Average DAU after release       | 11.80 users/day       |
| Percentage change               | +225.29%              |
| Total cards                     | 200                   |
| Cards stuck in-progress         | 58 (29%)              |
| Cards never moved from backlog  | 38 (19%)              |
| Total completions (post-release)| 103                   |
| 15% completion target verifiable| No (no pre-release baseline) |

---

## Known Limitations

- No pre-release status change data — 15% completion hypothesis cannot be evaluated
- No customer feedback or support ticket data in repository
- No user→card ownership mapping — cannot personalise card-level analysis
- Observation windows are unequal (110 days before vs 244 days after)
- No session duration data — engagement depth cannot be measured
