-- before_after_comparison.sql
-- Purpose: Compare average daily active users before and after Kanban feature release
--
-- Feature Release Date: 2018-06-02
--   Source: README.md — "On 2018-06-02, we released the Kanban Board on Shiptivity app"
--
-- Period Definitions:
--   BEFORE: 2018-02-03 to 2018-06-01 (days with any login activity, 119 calendar days)
--   RELEASE DAY: 2018-06-02 (excluded from both periods for clean comparison)
--   AFTER:  2018-06-03 to 2019-02-01 (days with any login activity, 243 calendar days)
--
-- Note: Observation windows are unequal (119 days before vs 243 days after).
--   Average DAU normalizes for this difference. The before-period has lower coverage
--   density (not every day has logins) which is acknowledged as a data limitation.
--
-- Zero-denominator protection: CASE WHEN to prevent division by zero

WITH daily_dau AS (
    SELECT
        date(login_timestamp, 'unixepoch') AS login_date,
        COUNT(DISTINCT user_id)            AS dau
    FROM login_history
    GROUP BY login_date
),
before_period AS (
    SELECT AVG(dau) AS avg_dau_before, COUNT(*) AS observed_days_before
    FROM daily_dau
    WHERE login_date < '2018-06-02'
),
after_period AS (
    SELECT AVG(dau) AS avg_dau_after, COUNT(*) AS observed_days_after
    FROM daily_dau
    WHERE login_date > '2018-06-02'
)
SELECT
    ROUND(b.avg_dau_before, 2)                                              AS avg_dau_before,
    ROUND(a.avg_dau_after, 2)                                               AS avg_dau_after,
    ROUND(a.avg_dau_after - b.avg_dau_before, 2)                           AS absolute_difference,
    CASE
        WHEN b.avg_dau_before = 0 THEN NULL
        ELSE ROUND(
            (a.avg_dau_after - b.avg_dau_before) / b.avg_dau_before * 100,
            2
        )
    END                                                                      AS pct_change,
    b.observed_days_before,
    a.observed_days_after
FROM before_period b, after_period a;
