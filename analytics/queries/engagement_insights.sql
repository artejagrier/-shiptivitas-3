-- engagement_insights.sql
-- Purpose: Additional engagement metrics supported by available data
-- All metrics derived from login_history and card_change_history

-- ── 1. Cards stranded in backlog (never moved) ───────────────────────────
SELECT 'Cards never moved from backlog' AS metric,
       COUNT(*) AS value
FROM card c
WHERE c.status = 'backlog'
  AND NOT EXISTS (
      SELECT 1 FROM card_change_history cch
      WHERE cch.cardID = c.id
        AND cch.oldStatus IS NOT NULL AND cch.oldStatus != ''
  );

-- ── 2. Cards currently in-progress (potentially stuck) ───────────────────
SELECT 'Cards currently in-progress' AS metric, COUNT(*) AS value
FROM card WHERE status = 'in-progress';

-- ── 3. Cards reopened (complete → in-progress) ───────────────────────────
SELECT 'Cards reopened (complete→in-progress)' AS metric, COUNT(*) AS value
FROM card_change_history
WHERE oldStatus = 'complete' AND newStatus = 'in-progress';

-- ── 4. Activity by day of week (post-release) ────────────────────────────
SELECT
    CASE CAST(strftime('%w', date(login_timestamp,'unixepoch')) AS INTEGER)
        WHEN 0 THEN 'Sunday'   WHEN 1 THEN 'Monday'  WHEN 2 THEN 'Tuesday'
        WHEN 3 THEN 'Wednesday' WHEN 4 THEN 'Thursday' WHEN 5 THEN 'Friday'
        WHEN 6 THEN 'Saturday'
    END AS day_of_week,
    COUNT(DISTINCT user_id)       AS total_active_users,
    COUNT(*)                      AS total_logins,
    ROUND(COUNT(*) * 1.0 / COUNT(DISTINCT date(login_timestamp,'unixepoch')), 2) AS avg_logins_per_day
FROM login_history
WHERE date(login_timestamp,'unixepoch') > '2018-06-02'
GROUP BY strftime('%w', date(login_timestamp,'unixepoch'))
ORDER BY CAST(strftime('%w', date(login_timestamp,'unixepoch')) AS INTEGER);

-- ── 5. User activity concentration (top vs bottom users) ─────────────────
SELECT
    user_id,
    COUNT(*) AS total_logins,
    MIN(date(login_timestamp,'unixepoch')) AS first_seen,
    MAX(date(login_timestamp,'unixepoch')) AS last_seen,
    COUNT(DISTINCT date(login_timestamp,'unixepoch')) AS active_days
FROM login_history
GROUP BY user_id
ORDER BY total_logins DESC
LIMIT 10;

-- ── 6. Month-over-month DAU trend post-release ───────────────────────────
SELECT
    strftime('%Y-%m', date(login_timestamp,'unixepoch')) AS month,
    ROUND(COUNT(DISTINCT user_id) * 1.0 /
        COUNT(DISTINCT date(login_timestamp,'unixepoch')), 2) AS avg_dau,
    COUNT(DISTINCT date(login_timestamp,'unixepoch')) AS days_observed
FROM login_history
WHERE date(login_timestamp,'unixepoch') > '2018-06-02'
GROUP BY month
ORDER BY month;
