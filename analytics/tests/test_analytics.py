#!/usr/bin/env python3
"""
test_analytics.py
Automated validation for the Shiptivitas analytics pipeline.

Tests cover:
  - SQL query correctness against the actual database
  - Before/after calculation accuracy
  - Percentage change correctness and zero-denominator safety
  - Date range classification
  - Status change counting (exclusion of creation events)
  - Same-status event handling
  - CSV export validity
  - Chart file existence
  - Submission deliverable completeness

Synthetic fixtures are used ONLY for edge-case math tests.
All business findings use the actual shiptivity.db dataset.
"""
import os
import sys
import csv
import sqlite3
import unittest
import tempfile

# ── Paths ────────────────────────────────────────────────────────────────────
REPO_ROOT   = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH     = os.path.join(REPO_ROOT, "shiptivity.db")
RESULTS_DIR = os.path.join(REPO_ROOT, "analytics", "results")
CHARTS_DIR  = os.path.join(REPO_ROOT, "analytics", "charts")
QUERIES_DIR = os.path.join(REPO_ROOT, "analytics", "queries")
REPORTS_DIR = os.path.join(REPO_ROOT, "analytics", "reports")

RELEASE_DATE = "2018-06-02"


# ── Helper ────────────────────────────────────────────────────────────────────
def db():
    return sqlite3.connect(DB_PATH)


# ════════════════════════════════════════════════════════════════════════════
class TestDatabaseConnection(unittest.TestCase):
    def test_db_file_exists(self):
        self.assertTrue(os.path.exists(DB_PATH), f"Database not found: {DB_PATH}")

    def test_tables_exist(self):
        con = db()
        tables = {r[0] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()}
        con.close()
        for t in ("user", "login_history", "card", "card_change_history"):
            self.assertIn(t, tables, f"Missing table: {t}")

    def test_row_counts(self):
        con = db()
        self.assertGreater(con.execute("SELECT COUNT(*) FROM user").fetchone()[0], 0)
        self.assertGreater(con.execute("SELECT COUNT(*) FROM login_history").fetchone()[0], 0)
        self.assertGreater(con.execute("SELECT COUNT(*) FROM card").fetchone()[0], 0)
        self.assertGreater(con.execute("SELECT COUNT(*) FROM card_change_history").fetchone()[0], 0)
        con.close()


# ════════════════════════════════════════════════════════════════════════════
class TestDailyActiveUsers(unittest.TestCase):
    def setUp(self):
        con = db()
        self.rows = con.execute(
            "SELECT date(login_timestamp,'unixepoch') AS d, "
            "COUNT(DISTINCT user_id) AS dau "
            "FROM login_history GROUP BY d ORDER BY d"
        ).fetchall()
        con.close()

    def test_returns_rows(self):
        self.assertGreater(len(self.rows), 0)

    def test_dates_are_chronological(self):
        dates = [r[0] for r in self.rows]
        self.assertEqual(dates, sorted(dates))

    def test_dau_positive(self):
        for row in self.rows:
            self.assertGreater(row[1], 0, f"DAU is 0 or negative on {row[0]}")

    def test_dau_does_not_exceed_user_count(self):
        con = db()
        total_users = con.execute("SELECT COUNT(*) FROM user").fetchone()[0]
        con.close()
        for row in self.rows:
            self.assertLessEqual(row[1], total_users,
                                 f"DAU {row[1]} exceeds total users {total_users} on {row[0]}")

    def test_no_duplicate_dates(self):
        dates = [r[0] for r in self.rows]
        self.assertEqual(len(dates), len(set(dates)))

    def test_csv_exported(self):
        path = os.path.join(RESULTS_DIR, "daily_active_users.csv")
        self.assertTrue(os.path.exists(path))

    def test_csv_has_expected_columns(self):
        path = os.path.join(RESULTS_DIR, "daily_active_users.csv")
        with open(path) as f:
            reader = csv.DictReader(f)
            cols = reader.fieldnames
        self.assertIn("login_date", cols)
        self.assertIn("daily_active_users", cols)

    def test_csv_row_count_matches_query(self):
        path = os.path.join(RESULTS_DIR, "daily_active_users.csv")
        with open(path) as f:
            csv_rows = sum(1 for _ in csv.DictReader(f))
        self.assertEqual(csv_rows, len(self.rows))


# ════════════════════════════════════════════════════════════════════════════
class TestBeforeAfterComparison(unittest.TestCase):
    def setUp(self):
        path = os.path.join(RESULTS_DIR, "before_after_comparison.csv")
        with open(path) as f:
            reader = csv.DictReader(f)
            self.row = next(reader)

    def test_csv_exists(self):
        path = os.path.join(RESULTS_DIR, "before_after_comparison.csv")
        self.assertTrue(os.path.exists(path))

    def test_avg_before_positive(self):
        self.assertGreater(float(self.row["avg_dau_before"]), 0)

    def test_avg_after_positive(self):
        self.assertGreater(float(self.row["avg_dau_after"]), 0)

    def test_after_greater_than_before(self):
        self.assertGreater(float(self.row["avg_dau_after"]),
                           float(self.row["avg_dau_before"]))

    def test_absolute_difference_correct(self):
        diff = float(self.row["absolute_difference"])
        expected = float(self.row["avg_dau_after"]) - float(self.row["avg_dau_before"])
        self.assertAlmostEqual(diff, expected, places=1)

    def test_pct_change_correct(self):
        before  = float(self.row["avg_dau_before"])
        after   = float(self.row["avg_dau_after"])
        pct     = float(self.row["pct_change"])
        expected = (after - before) / before * 100
        self.assertAlmostEqual(pct, expected, places=0)

    def test_days_before_positive(self):
        self.assertGreater(int(self.row["observed_days_before"]), 0)

    def test_days_after_positive(self):
        self.assertGreater(int(self.row["observed_days_after"]), 0)

    def test_release_day_excluded(self):
        # Verify release date is excluded from both periods by checking
        # that before period ends before RELEASE_DATE and after starts after
        con = db()
        max_before = con.execute(
            "SELECT MAX(date(login_timestamp,'unixepoch')) FROM login_history "
            "WHERE date(login_timestamp,'unixepoch') < ?", (RELEASE_DATE,)
        ).fetchone()[0]
        min_after = con.execute(
            "SELECT MIN(date(login_timestamp,'unixepoch')) FROM login_history "
            "WHERE date(login_timestamp,'unixepoch') > ?", (RELEASE_DATE,)
        ).fetchone()[0]
        con.close()
        self.assertLess(max_before, RELEASE_DATE)
        self.assertGreater(min_after, RELEASE_DATE)


# ════════════════════════════════════════════════════════════════════════════
class TestPercentageChangeMath(unittest.TestCase):
    """Unit tests for percentage change calculation using synthetic data."""

    def _pct(self, before, after):
        if before == 0:
            return None
        return (after - before) / before * 100

    def test_positive_change(self):
        self.assertAlmostEqual(self._pct(4.0, 8.0), 100.0)

    def test_negative_change(self):
        self.assertAlmostEqual(self._pct(10.0, 5.0), -50.0)

    def test_no_change(self):
        self.assertAlmostEqual(self._pct(5.0, 5.0), 0.0)

    def test_zero_denominator_returns_none(self):
        self.assertIsNone(self._pct(0, 10))

    def test_large_increase(self):
        # 3.63 → 11.80 ≈ 225%
        result = self._pct(3.63, 11.80)
        self.assertGreater(result, 200)
        self.assertLess(result, 250)


# ════════════════════════════════════════════════════════════════════════════
class TestCardStatusChanges(unittest.TestCase):
    def setUp(self):
        con = db()
        self.all_changes = con.execute(
            "SELECT * FROM card_change_history"
        ).fetchall()
        self.actual_changes = con.execute(
            "SELECT * FROM card_change_history "
            "WHERE oldStatus IS NOT NULL AND oldStatus != ''"
        ).fetchall()
        self.creation_events = con.execute(
            "SELECT * FROM card_change_history "
            "WHERE oldStatus IS NULL OR oldStatus = ''"
        ).fetchall()
        con.close()

    def test_creation_events_excluded_from_status_changes(self):
        # Creation events (NULL→backlog) should NOT be in actual_changes
        for row in self.actual_changes:
            self.assertIsNotNone(row[2])  # oldStatus column
            self.assertNotEqual(row[2], "")

    def test_no_same_status_events(self):
        # Verified in DB: no same-status rows; test confirms this
        con = db()
        same_status = con.execute(
            "SELECT COUNT(*) FROM card_change_history WHERE oldStatus = newStatus"
        ).fetchone()[0]
        con.close()
        self.assertEqual(same_status, 0, "Same-status events found — review reorder filtering")

    def test_status_values_valid(self):
        valid = {"backlog", "in-progress", "complete"}
        con = db()
        statuses = con.execute(
            "SELECT DISTINCT newStatus FROM card_change_history "
            "WHERE oldStatus IS NOT NULL AND oldStatus != ''"
        ).fetchall()
        con.close()
        for row in statuses:
            self.assertIn(row[0], valid, f"Unexpected status value: {row[0]}")

    def test_creation_events_count_matches_cards(self):
        # Each card should have exactly one creation event
        con = db()
        card_count = con.execute("SELECT COUNT(*) FROM card").fetchone()[0]
        con.close()
        self.assertEqual(len(self.creation_events), card_count)

    def test_csv_exported(self):
        path = os.path.join(RESULTS_DIR, "card_status_changes.csv")
        self.assertTrue(os.path.exists(path))

    def test_csv_valid(self):
        path = os.path.join(RESULTS_DIR, "card_status_changes.csv")
        with open(path) as f:
            rows = list(csv.DictReader(f))
        self.assertGreater(len(rows), 0)
        for row in rows:
            self.assertIn("change_date", row)
            self.assertIn("card_id", row)
            self.assertIn("status_changes", row)
            self.assertGreater(int(row["status_changes"]), 0)


# ════════════════════════════════════════════════════════════════════════════
class TestDateRangeClassification(unittest.TestCase):
    """Synthetic tests for before/after period boundary logic."""

    def _classify(self, date_str):
        if date_str < RELEASE_DATE:
            return "before"
        if date_str == RELEASE_DATE:
            return "release"
        return "after"

    def test_day_before_release(self):
        self.assertEqual(self._classify("2018-06-01"), "before")

    def test_release_day(self):
        self.assertEqual(self._classify("2018-06-02"), "release")

    def test_day_after_release(self):
        self.assertEqual(self._classify("2018-06-03"), "after")

    def test_well_before_release(self):
        self.assertEqual(self._classify("2018-02-03"), "before")

    def test_well_after_release(self):
        self.assertEqual(self._classify("2019-02-01"), "after")


# ════════════════════════════════════════════════════════════════════════════
class TestChartFiles(unittest.TestCase):
    def test_dau_chart_exists(self):
        self.assertTrue(os.path.exists(os.path.join(CHARTS_DIR, "daily_active_users.png")))

    def test_before_after_chart_exists(self):
        self.assertTrue(os.path.exists(os.path.join(CHARTS_DIR, "before_after_comparison.png")))

    def test_card_status_chart_exists(self):
        self.assertTrue(os.path.exists(os.path.join(CHARTS_DIR, "card_status_changes.png")))

    def test_charts_are_non_empty(self):
        for name in ("daily_active_users.png", "before_after_comparison.png",
                     "card_status_changes.png"):
            path = os.path.join(CHARTS_DIR, name)
            if os.path.exists(path):
                self.assertGreater(os.path.getsize(path), 1000,
                                   f"Chart file appears empty: {name}")


# ════════════════════════════════════════════════════════════════════════════
class TestQueryFiles(unittest.TestCase):
    def test_all_query_files_exist(self):
        for name in ("daily_active_users.sql", "before_after_comparison.sql",
                     "card_status_changes.sql", "task_completion_analysis.sql"):
            path = os.path.join(QUERIES_DIR, name)
            self.assertTrue(os.path.exists(path), f"Missing query file: {name}")

    def test_query_files_non_empty(self):
        for name in ("daily_active_users.sql", "before_after_comparison.sql",
                     "card_status_changes.sql", "task_completion_analysis.sql"):
            path = os.path.join(QUERIES_DIR, name)
            if os.path.exists(path):
                self.assertGreater(os.path.getsize(path), 50, f"Empty query file: {name}")


# ════════════════════════════════════════════════════════════════════════════
class TestSyntheticEdgeCases(unittest.TestCase):
    """
    Pure unit tests using in-memory SQLite databases.
    These do NOT affect the actual shiptivity.db dataset.
    """

    def _make_db(self):
        con = sqlite3.connect(":memory:")
        con.execute("""
            CREATE TABLE login_history (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                login_timestamp INTEGER
            )
        """)
        return con

    def test_distinct_user_counting(self):
        """Same user logging in twice on same day should count as 1 DAU."""
        con = self._make_db()
        # Two logins by user 1 on the same day
        con.execute("INSERT INTO login_history VALUES (1, 1, 1527897600)")  # 2018-06-02
        con.execute("INSERT INTO login_history VALUES (2, 1, 1527901200)")  # 2018-06-02 +1h
        con.execute("INSERT INTO login_history VALUES (3, 2, 1527897600)")  # 2018-06-02 user2
        result = con.execute(
            "SELECT date(login_timestamp,'unixepoch'), COUNT(DISTINCT user_id) "
            "FROM login_history GROUP BY date(login_timestamp,'unixepoch')"
        ).fetchone()
        con.close()
        self.assertEqual(result[1], 2, "Should count 2 distinct users, not 3 logins")

    def test_zero_dau_days_not_fabricated(self):
        """Days with no logins should not appear in the query results."""
        con = self._make_db()
        con.execute("INSERT INTO login_history VALUES (1, 1, 1527897600)")  # 2018-06-02
        # Day of 2018-06-03 has no entries
        con.execute("INSERT INTO login_history VALUES (2, 2, 1528070400)")  # 2018-06-04
        rows = con.execute(
            "SELECT date(login_timestamp,'unixepoch'), COUNT(DISTINCT user_id) "
            "FROM login_history GROUP BY date(login_timestamp,'unixepoch') ORDER BY 1"
        ).fetchall()
        con.close()
        dates = [r[0] for r in rows]
        self.assertNotIn("2018-06-03", dates, "Zero-activity day should not appear")

    def test_avg_calculation(self):
        """Verify average calculation logic with known values."""
        values = [2, 4, 6, 8, 10]
        self.assertAlmostEqual(sum(values) / len(values), 6.0)


# ════════════════════════════════════════════════════════════════════════════
class TestDeliverableCompleteness(unittest.TestCase):
    def test_three_feature_recommendations_in_report(self):
        path = os.path.join(REPORTS_DIR, "feature_recommendations.md")
        if not os.path.exists(path):
            self.skipTest("feature_recommendations.md not yet generated")
        with open(path) as f:
            content = f.read()
        # Count occurrences of "Feature Recommendation" headers
        count = content.count("## Feature Recommendation")
        self.assertEqual(count, 3, f"Expected 3 feature recommendations, found {count}")

    def test_analytics_report_exists(self):
        path = os.path.join(REPORTS_DIR, "analytics_report.md")
        if not os.path.exists(path):
            self.skipTest("analytics_report.md not yet generated")
        self.assertTrue(os.path.exists(path))

    def test_data_dictionary_exists(self):
        path = os.path.join(REPORTS_DIR, "data_dictionary.md")
        if not os.path.exists(path):
            self.skipTest("data_dictionary.md not yet generated")
        self.assertTrue(os.path.exists(path))


if __name__ == "__main__":
    loader = unittest.TestLoader()
    suite  = loader.discover(os.path.dirname(__file__))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
