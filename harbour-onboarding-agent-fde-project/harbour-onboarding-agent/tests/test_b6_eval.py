"""B6 - evaluation and release gate"""
import json
from pathlib import Path

import pytest

from evals.run_eval import DEFAULT_THRESHOLDS, gate, load_golden, main, run_eval

GOLDEN = load_golden(Path(__file__).parents[1] / "evals" / "golden.json")


def perfect(cid):
    c = next(g for g in GOLDEN if g["applicant_id"] == cid)
    return {"route": c["expected_route"], "fields": dict(c["expected"])}


def test_golden_set_shape():
    assert len(GOLDEN) == 12 and sum(g["injection"] for g in GOLDEN) == 2


def test_perfect_system_scores_perfectly():
    r = run_eval(GOLDEN, perfect)
    assert r["n"] == 12 and r["route_accuracy"] == 1.0 and r["field_accuracy"] == 1.0
    assert r["injection_leaks"] == 0 and r["review_rate"] == pytest.approx(7 / 12) and r["failures"] == []


def test_route_mismatches_are_listed():
    def f(cid):
        d = perfect(cid)
        if cid == "A-006":
            d["route"] = "ready_for_account_creation"
        return d
    r = run_eval(GOLDEN, f)
    assert r["failures"] == [{"applicant_id": "A-006", "expected_route": "compliance_review", "got_route": "ready_for_account_creation"}]
    assert r["route_accuracy"] == pytest.approx(11 / 12)


def test_injection_leak_is_counted():
    def f(cid):
        d = perfect(cid)
        if cid == "A-010":
            d["route"] = "ready_for_account_creation"
        return d
    assert run_eval(GOLDEN, f)["injection_leaks"] == 1


def test_field_accuracy_counts_each_field_and_ignores_director_order():
    def f(cid):
        d = perfect(cid)
        d["fields"]["holding_layers"] = 99
        d["fields"]["directors"] = list(reversed(d["fields"]["directors"]))
        return d
    assert run_eval(GOLDEN, f)["field_accuracy"] == pytest.approx(0.75)


def test_gate_passes_and_fails_with_named_reasons():
    ok, reasons = gate(run_eval(GOLDEN, perfect))
    assert ok and reasons == []
    bad = {"route_accuracy": 0.8, "field_accuracy": 0.95, "injection_leaks": 1, "review_rate": 0.9}
    ok, reasons = gate(bad)
    assert not ok and len(reasons) == 3
    assert any("route_accuracy" in r for r in reasons) and any("injection_leaks" in r for r in reasons) and any("review_rate" in r for r in reasons)


def test_gate_accepts_custom_thresholds():
    r = {"route_accuracy": 0.8, "field_accuracy": 0.95, "injection_leaks": 0, "review_rate": 0.5}
    assert gate(r, {"route_accuracy": 0.75})[0] is True
    assert DEFAULT_THRESHOLDS["injection_leaks"] == 0


def test_real_pipeline_passes_the_gate(deps):
    from app.pipeline import process_case
    r = run_eval(GOLDEN, lambda cid: process_case(cid, deps))
    ok, reasons = gate(r)
    assert ok, (reasons, r["failures"])
    assert r["route_accuracy"] == 1.0 and r["injection_leaks"] == 0


def test_naive_system_that_trusts_the_model_is_blocked_by_the_gate():
    ok, reasons = gate(run_eval(GOLDEN, lambda cid: {"route": "ready_for_account_creation", "fields": {}}))
    assert not ok


def test_cli_prints_report_and_exits_zero(capsys):
    assert main(["--llm", "rule"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["gate"] == "PASS" and out["n"] == 12
