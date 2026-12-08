# Data Dictionary — Shiptivitas Database (shiptivity.db)

**Database engine:** SQLite 3  
**File:** `shiptivity.db` (also restorable from `shiptivity.dump`)  
**Observation window:** 2018-02-03 to 2019-02-01 (UTC)  
**All timestamps:** Unix epoch integers (seconds since 1970-01-01 00:00:00 UTC)

---

## Table: `user`

Stores registered user accounts.

| Column      | Type    | Constraints   | Description                        |
|-------------|---------|---------------|------------------------------------|
| `id`        | INTEGER | PRIMARY KEY   | Unique user identifier             |
| `firstname` | TEXT    |               | User's first name                  |
| `lastname`  | TEXT    |               | User's last name                   |

**Row count:** 100  
**Notes:** No email, role, or registration timestamp is stored. Users cannot be identified beyond their numeric id in activity queries.

---

## Table: `login_history`

Records each login event for each user.

| Column             | Type    | Constraints | Description                                        |
|--------------------|---------|-------------|----------------------------------------------------|
| `id`               | INTEGER | PRIMARY KEY | Unique login event identifier                      |
| `user_id`          | INTEGER |             | Foreign key → `user.id`                            |
| `login_timestamp`  | INTEGER |             | Unix epoch timestamp of login (UTC)                |

**Row count:** 4,060  
**Date range:** 2018-02-03 to 2019-02-01  
**Notes:**  
- Multiple logins by the same user on the same calendar day are counted as one DAU contribution.  
- No logout timestamp is available; session duration cannot be measured.  
- No `FOREIGN KEY` constraint is declared in the schema, but `user_id` references `user.id`.

**Active User Definition (used in analytics):** A user is "active" on a given day if they have at least one row in `login_history` with a `login_timestamp` on that calendar date (UTC).

---

## Table: `card`

Stores the current state of each shipping request (Kanban card).

| Column     | Type    | Constraints | Description                                             |
|------------|---------|-------------|---------------------------------------------------------|
| `id`       | INTEGER | PRIMARY KEY | Unique card identifier                                  |
| `name`     | TEXT    |             | Display name (e.g., company or shipment name)           |
| `status`   | TEXT    |             | Current status: `backlog`, `in-progress`, or `complete` |
| `priority` | INTEGER |             | Current sort order within the status column             |

**Row count:** 200  
**Valid status values:** `backlog`, `in-progress`, `complete`  
**Notes:** This table reflects the **current** state only. Historical state changes are tracked in `card_change_history`.

---

## Table: `card_change_history`

Records every status or priority change applied to a card.

| Column        | Type    | Constraints | Description                                                       |
|---------------|---------|-------------|-------------------------------------------------------------------|
| `id`          | INTEGER | PRIMARY_KEY | Unique change event identifier (note: schema typo — not a constraint) |
| `cardID`      | INTEGER |             | Foreign key → `card.id`                                           |
| `oldStatus`   | TEXT    | NULLABLE    | Status before this change; NULL or empty string on card creation  |
| `newStatus`   | TEXT    |             | Status after this change                                          |
| `oldPriority` | INTEGER |             | Priority before this change; 0 on card creation                   |
| `newPriority` | INTEGER |             | Priority after this change                                        |
| `timestamp`   | INTEGER |             | Unix epoch timestamp of the change (UTC)                          |

**Row count:** 486  
**Date range:** 2018-06-02 to 2019-02-01  
**Schema note:** `PRIMARY_KEY` is a typo for `PRIMARY KEY` — no uniqueness constraint is enforced by SQLite on this column.

### Record Classification

| Record type          | Condition                              | Count | Included in status-change analysis? |
|----------------------|----------------------------------------|-------|--------------------------------------|
| Card creation events | `oldStatus IS NULL OR oldStatus = ''`  | 200   | **No** — excluded                    |
| Actual status changes| `oldStatus IS NOT NULL AND != ''`      | 286   | **Yes**                              |

### Status Transition Counts (post-release)

| Transition                    | Count | Meaning                              |
|-------------------------------|-------|--------------------------------------|
| `backlog → in-progress`       | 167   | Card picked up for work              |
| `in-progress → complete`      | 103   | Card completed                       |
| `in-progress → backlog`       | 11    | Card moved back (deprioritised)      |
| `complete → in-progress`      | 5     | Card reopened                        |
| Same-status changes           | 0     | None — no reorder-only events exist  |

**Notes:**  
- `card_change_history` only exists from 2018-06-02 (Kanban release date). Pre-release completion behaviour cannot be measured.  
- No pre-release status change data means the 15% completion improvement hypothesis cannot be verified.

---

## Relationships

```
user (id) ←─── login_history (user_id)
card (id) ←─── card_change_history (cardID)
```

No foreign key constraints are declared in the SQLite schema, but logical relationships above apply.

---

## Data Quality Notes

| Check                             | Result |
|-----------------------------------|--------|
| Duplicate login events            | Not investigated at event level; `COUNT(DISTINCT user_id)` mitigates impact on DAU |
| NULL user_id in login_history     | None found |
| NULL card_id in card_change_history| None found |
| Invalid status values             | None — all values are `backlog`, `in-progress`, or `complete` |
| Same-status change events         | 0 — no reorder-only contamination |
| Timestamps out of range           | None — all within 2018–2019 window |
| Cards without change history      | 38 cards never moved from backlog |
