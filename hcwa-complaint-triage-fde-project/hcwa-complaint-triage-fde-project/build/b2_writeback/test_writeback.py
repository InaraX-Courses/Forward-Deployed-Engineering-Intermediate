import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import pytest
from fake_fieldflow import FakeFieldFlow
import writeback as wb

P = {"complaint_id": "SD70001", "category": "Low pressure", "urgency": "P2"}

def test_happy_path():
    api, slept = FakeFieldFlow(), []
    assert wb.safe_create(api, P, sleep=slept.append).startswith("WO-")
    assert len(api.orders) == 1 and slept == []

def test_backoff_then_success():
    api, slept = FakeFieldFlow(fail_before=2), []
    wb.safe_create(api, P, sleep=slept.append)
    assert slept == [0.5, 1] and len(api.orders) == 1

def test_lost_reply_does_not_create_a_duplicate():
    api = FakeFieldFlow(lose_reply_on=[1])
    wo = wb.safe_create(api, P, sleep=lambda s: None)
    assert len(api.orders) == 1 and wo == api.orders[0]["work_order_id"]

def test_existing_order_is_reused_without_calling_create():
    api = FakeFieldFlow()
    first = wb.safe_create(api, P, sleep=lambda s: None)
    assert wb.safe_create(api, P, sleep=lambda s: None) == first and api.calls == 1

def test_gives_up_after_max_attempts_without_final_sleep():
    api, slept = FakeFieldFlow(fail_before=99), []
    with pytest.raises(wb.WriteFailed):
        wb.safe_create(api, P, max_attempts=3, sleep=slept.append)
    assert slept == [0.5, 1] and api.calls == 3

def test_bad_data_is_rejected_before_any_call():
    api = FakeFieldFlow()
    with pytest.raises(ValueError):
        wb.safe_create(api, {"category": "x"}, sleep=lambda s: None)
    assert api.calls == 0

A = [{"triage_ref": f"TR{i}", "complaint_id": f"SD{i}", "category": "Meter fault", "urgency": "P2"} for i in range(1, 7)]
A[0]["urgency"] = "P1"
def wo(n, cid, cat="Meter fault", urg="P2", by="service-account", st="Open"):
    return {"work_order_id": f"WO-{n}", "complaint_id": cid, "category": cat, "urgency": urg, "created_by": by, "status": st}

def test_reconcile_finds_each_problem():
    W = [wo(1, "SD1", urg="P2"), wo(2, "SD2", cat="Low pressure"), wo(3, "SD3"), wo(4, "SD3"),
         wo(5, "SD5", st="Cancelled"), wo(6, "SD999", by="supervisor-a")]
    assert wb.reconcile(A, W) == {"missing": ["SD4", "SD6"], "duplicates": ["SD3"], "changed": ["SD2"],
                                  "downgraded": ["SD1"], "cancelled": ["SD5"], "unexpected": ["WO-6"]}

def test_reconcile_clean_day():
    W = [wo(i, f"SD{i}", urg="P1" if i == 1 else "P2") for i in range(1, 7)]
    assert all(v == [] for v in wb.reconcile(A, W).values())

def test_reconcile_real_files_run():
    import csv
    d = os.path.join(os.path.dirname(__file__), "..", "..", "data")
    rd = lambda n: list(csv.DictReader(open(os.path.join(d, n), newline="", encoding="utf-8")))
    r = wb.reconcile(rd("triage_approved_day.csv"), rd("fieldflow_orders_day.csv"))
    assert set(r) == {"missing", "duplicates", "changed", "downgraded", "cancelled", "unexpected"}
