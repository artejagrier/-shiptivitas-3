-- daily_active_users.sql
-- Purpose: Count distinct active users per calendar day
--
-- Active User Definition:
--   A user is considered "active" on a given day if they appear in login_history
--   with a login_timestamp on that date.
--
-- Timezone: UTC (SQLite stores Unix epoch; no timezone offset applied)
-- Double-counting prevention: COUNT(DISTINCT user_id) per date
-- Data source: login_history table
-- Observation window: 2018-02-03 to 2019-02-01 (full dataset range)

SELECT
    date(login_timestamp, 'unixepoch')  AS login_date,
    COUNT(DISTINCT user_id)             AS daily_active_users
FROM login_history
GROUP BY login_date
ORDER BY login_date;
