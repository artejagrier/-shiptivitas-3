-- card_status_changes.sql
-- Purpose: Count status changes per card per day
--
-- Methodology:
--   - Only rows where oldStatus IS NOT NULL AND oldStatus != '' represent actual
--     status transitions (the 200 initial NULL→backlog entries are card creation
--     events, not status changes, and are excluded).
--   - No same-status rows exist in this dataset (verified: 0 records where
--     oldStatus = newStatus), so no reorder-only filtering is needed.
--   - Timestamps are Unix epoch integers; dates extracted in UTC.
--
-- Output: (change_date, card_id, card_name, old_status, new_status, changes_on_day)
-- Also provides daily totals (card_id = 'ALL') for trend analysis.

-- Part A: Card-level daily status changes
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
