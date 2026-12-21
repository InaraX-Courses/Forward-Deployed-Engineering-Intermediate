"""B1 - Analyse the integration test log (standard library only).

Columns of data/api_test_log.csv: test_id, system, test, input, observed_result, response_time_ms, notes.
Run the tests:  pytest build/b1_api_log -q
"""
import csv
import re

RISK_WORDS = ["empty body", "silent", "duplicate", "no idempotency", "outcome unknown", "accepts invalid"]


def load_tests(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def risky_tests(rows):
    """Return the test_ids where observed_result or notes contains any RISK_WORDS (case-insensitive)."""
    raise NotImplementedError


def tested_rates(rows, system):
    """For rows of this system whose test is 'Rate test: N calls per second ...', return
    [(N, all_answered)] sorted by N. all_answered is False when observed_result mentions 'empty body'
    or 'error'; otherwise True."""
    raise NotImplementedError


def design_limit(rows, system):
    """Highest tested rate that was fully answered, minus 1 as a safety margin. None if no rate test."""
    raise NotImplementedError


def slowest(rows, n=3):
    """Return the n (test_id, response_time_ms) pairs with the largest response times, slowest first.
    Ignore rows with an empty response_time_ms."""
    raise NotImplementedError


def peak_ratio(rows):
    """AquaBill 'Latency at HH:MM' tests: return the slowest time divided by the fastest (a float).
    Return None if fewer than two such tests."""
    raise NotImplementedError


if __name__ == "__main__":
    rows = load_tests("data/api_test_log.csv")
    print("risky:", risky_tests(rows))
    for s in ("AquaBill gateway", "FieldFlow API"):
        print(s, tested_rates(rows, s), "design limit", design_limit(rows, s))
    print("slowest:", slowest(rows))
    print("peak ratio:", peak_ratio(rows))
