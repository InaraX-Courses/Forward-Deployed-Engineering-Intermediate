"""B3 - Release gate for a new model version, and the change-board deadline (standard library only).

data/release_test_runs.csv has columns: measure, version_1_3, version_1_4.
data/change_board_calendar.csv has: board_meeting_date, day, submissions_close_date, submissions_close_day.
Run the tests:  pytest build/b3_release_gate -q
"""
import csv
from datetime import date, timedelta


def load_measures(path):
    """Return a list of dicts: {"measure": str, "old": float, "new": float}."""
    raise NotImplementedError


def gate(rows, max_overall_drop=2.0):
    """Decide whether version 1.4 (new) may replace 1.3 (old). Return
    {"passed": bool, "reasons": [str], "improved": [str]}.

    Block (add a reason) when:
      - the measure whose name starts with 'Overall' falls by MORE than max_overall_drop points
        (reason starts with 'overall')
      - ANY measure whose name contains 'recall' falls at all (reason starts with 'recall: <measure>')
    'improved' lists the measures that rose, except any with 'seconds' in the name.
    Improvements never cancel a block. passed = no reasons.
    """
    raise NotImplementedError


def latest_board_meeting(calendar_rows, pilot_date, lead_days=14):
    """Return (meeting_date, submissions_close_date) as ISO strings: the LAST board meeting on or before
    pilot_date minus lead_days. Return None if there is none. Dates are 'YYYY-MM-DD' strings."""
    raise NotImplementedError


def earliest_pilot(meeting_date, lead_days=14):
    """If approval happens on meeting_date, return the first MONDAY on or after meeting_date + lead_days
    (an ISO string)."""
    raise NotImplementedError


if __name__ == "__main__":
    rows = load_measures("data/release_test_runs.csv")
    print(gate(rows))
    cal = list(csv.DictReader(open("data/change_board_calendar.csv", newline="", encoding="utf-8")))
    print(latest_board_meeting(cal, "2027-04-12"))
