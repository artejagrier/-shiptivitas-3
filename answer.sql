-- answer.sql — Shiptivitas Task 3
-- Feature release date: 2018-06-02
-- Database: SQLite 3 (shiptivity.db)
-- Timezone: UTC (all timestamps stored as Unix epoch integers)

-- ══════════════════════════════════════════════════════════════════════════
-- PART 1: Daily average users before and after the Kanban feature change
-- ══════════════════════════════════════════════════════════════════════════
-- Active User Definition: a user is "active" on a day if they appear in
-- login_history with a login_timestamp on that calendar date (UTC).
-- Release day (2018-06-02) is excluded from both periods for a clean split.
-- Zero-denominator protected via CASE WHEN guard.

WITH daily_dau AS (
    SELECT
        date(login_timestamp, 'unixepoch') AS login_date,
        COUNT(DISTINCT user_id)            AS dau
    FROM login_history
    GROUP BY login_date
),
before_period AS (
    SELECT
        AVG(dau)   AS avg_dau_before,
        COUNT(*)   AS observed_days_before
    FROM daily_dau
    WHERE login_date < '2018-06-02'
),
after_period AS (
    SELECT
        AVG(dau)   AS avg_dau_after,
        COUNT(*)   AS observed_days_after
    FROM daily_dau
    WHERE login_date > '2018-06-02'
)
SELECT
    ROUND(b.avg_dau_before, 2)                                           AS avg_dau_before,
    ROUND(a.avg_dau_after, 2)                                            AS avg_dau_after,
    ROUND(a.avg_dau_after - b.avg_dau_before, 2)                        AS absolute_difference,
    CASE
        WHEN b.avg_dau_before = 0 THEN NULL
        ELSE ROUND(
            (a.avg_dau_after - b.avg_dau_before) / b.avg_dau_before * 100, 2
        )
    END                                                                   AS pct_change,
    b.observed_days_before,
    a.observed_days_after
FROM before_period b, after_period a;

-- Expected output:
--   avg_dau_before | avg_dau_after | absolute_difference | pct_change | observed_days_before | observed_days_after
--   3.63           | 11.8          | 8.17                | 225.29     | 110                  | 244


-- ══════════════════════════════════════════════════════════════════════════
-- PART 2: Number of status changes by card (per card, per day)
-- ══════════════════════════════════════════════════════════════════════════
-- Methodology:
--   - Only rows where oldStatus IS NOT NULL AND oldStatus != '' are actual
--     status transitions. The 200 initial NULL→backlog entries are card
--     creation events and are excluded.
--   - No same-status rows exist in this dataset (verified: 0 records).
--   - Timestamps are Unix epoch integers; dates extracted in UTC.

SELECT
    date(cch.timestamp, 'unixepoch')    AS change_date,
    cch.cardID                          AS card_id,
    c.name                              AS card_name,
    cch.oldStatus                       AS from_status,
    cch.newStatus                       AS to_status,
    COUNT(*)                            AS status_changes
FROM card_change_history cch
LEFT JOIN card c ON c.id = cch.cardID
WHERE cch.oldStatus IS NOT NULL
  AND cch.oldStatus != ''
GROUP BY change_date, cch.cardID, cch.oldStatus, cch.newStatus
ORDER BY change_date, cch.cardID;

-- Summary statistics for status changes:
-- Total actual status transitions: 286
-- backlog → in-progress:   167
-- in-progress → complete:  103
-- in-progress → backlog:    11
-- complete → in-progress:    5
