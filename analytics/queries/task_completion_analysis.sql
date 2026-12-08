-- task_completion_analysis.sql
-- Purpose: Measure task completion before and after Kanban feature release
--
-- Availability Assessment:
--   The card_change_history table begins on 2018-06-02 (the release date itself).
--   There are NO status change records prior to 2018-06-02. This means we cannot
--   measure how many tasks were completed BEFORE the Kanban release because that
--   data was not collected.
--
--   Consequence: The original business hypothesis — "increase tasks marked complete
--   by 15%" — CANNOT be evaluated with this dataset. We can only describe
--   completion behaviour within the post-release period.
--
-- What we CAN measure:
--   - Daily completed tasks (in-progress → complete) after release
--   - Total completions in dataset
--   - Completion rate trends over sub-periods within the post-release window

WITH completion_events AS (
    SELECT
        date(timestamp, 'unixepoch') AS completion_date,
        cardID                       AS card_id
    FROM card_change_history
    WHERE newStatus = 'complete'
      AND oldStatus = 'in-progress'
),
daily_completions AS (
    SELECT
        completion_date,
        COUNT(*)           AS completed_tasks,
        COUNT(DISTINCT card_id) AS unique_cards_completed
    FROM completion_events
    GROUP BY completion_date
),
-- Split post-release into early (first 90 days) vs late (remainder)
-- to detect whether completion rate changed over time
early_period AS (
    SELECT AVG(completed_tasks) AS avg_daily_completions, COUNT(*) AS days
    FROM daily_completions
    WHERE completion_date BETWEEN '2018-06-02' AND '2018-08-31'
),
late_period AS (
    SELECT AVG(completed_tasks) AS avg_daily_completions, COUNT(*) AS days
    FROM daily_completions
    WHERE completion_date > '2018-08-31'
)
SELECT
    'Full post-release period'               AS period,
    MIN(completion_date)                     AS start_date,
    MAX(completion_date)                     AS end_date,
    SUM(completed_tasks)                     AS total_completions,
    COUNT(*)                                 AS active_completion_days,
    ROUND(AVG(completed_tasks), 2)           AS avg_daily_completions
FROM daily_completions
UNION ALL
SELECT
    'Early post-release (Jun–Aug 2018)',
    '2018-06-02', '2018-08-31',
    NULL,
    e.days,
    ROUND(e.avg_daily_completions, 2)
FROM early_period e
UNION ALL
SELECT
    'Late post-release (Sep 2018–Feb 2019)',
    '2018-09-01', '2019-02-01',
    NULL,
    l.days,
    ROUND(l.avg_daily_completions, 2)
FROM late_period l;

-- Limitation note:
-- The 15% completion target cannot be verified because pre-release completion
-- data does not exist in this database. The Kanban feature was the MECHANISM
-- for tracking status, so its absence in the before-period is expected.
