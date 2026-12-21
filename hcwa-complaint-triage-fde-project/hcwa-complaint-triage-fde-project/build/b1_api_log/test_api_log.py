import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import api_log as al

def r(i, system, test, obs, ms="", notes=""):
    return {"test_id": i, "system": system, "test": test, "input": "", "observed_result": obs, "response_time_ms": ms, "notes": notes}

ROWS = [
    r("T1", "A", "Rate test: 2 calls per second for 2 minutes", "All answered", "100"),
    r("T2", "A", "Rate test: 4 calls per second for 2 minutes", "All answered", "200"),
    r("T3", "A", "Rate test: 6 calls per second for 2 minutes", "About 1 in 5 calls returned HTTP 200 with an empty body", "30000"),
    r("T4", "B", "Rate test: 10 calls per second", "All answered", "800"),
    r("T5", "B", "Create same work order twice", "Two work orders created", "1000", "No idempotency key supported"),
    r("T6", "B", "Send a date as 31/02", "Accepted; stored empty", "500", "Accepts invalid data silently"),
    r("T7", "A", "Fetch customer", "Success", "", "Fine"),
    r("T8", "AquaBill gateway", "Latency at 02:00", "Success", "950"),
    r("T9", "AquaBill gateway", "Latency at 09:00", "Success", "9500"),
]

def test_risky_tests():
    assert al.risky_tests(ROWS) == ["T3", "T5", "T6"]

def test_tested_rates():
    assert al.tested_rates(ROWS, "A") == [(2, True), (4, True), (6, False)]
    assert al.tested_rates(ROWS, "B") == [(10, True)]

def test_design_limit():
    assert al.design_limit(ROWS, "A") == 3
    assert al.design_limit(ROWS, "B") == 9
    assert al.design_limit(ROWS, "C") is None

def test_slowest_ignores_blank_times():
    assert al.slowest(ROWS, 2) == [("T3", 30000), ("T9", 9500)]

def test_peak_ratio():
    assert al.peak_ratio(ROWS) == 10.0
    assert al.peak_ratio(ROWS[:3]) is None

def test_real_file():
    rows = al.load_tests(os.path.join(os.path.dirname(__file__), "..", "..", "data", "api_test_log.csv"))
    assert len(rows) == 26
