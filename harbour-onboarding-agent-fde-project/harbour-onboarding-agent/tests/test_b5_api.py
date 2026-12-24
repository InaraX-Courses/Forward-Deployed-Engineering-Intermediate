"""B5 - service API, kill switch, metrics"""
import httpx
import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.fakes import RuleBasedLLM
from app.metrics import Metrics, PRICE_IN_PER_M, PRICE_OUT_PER_M
from app.pipeline import Deps


def test_health_and_ready(api):
    assert api.get("/health").json() == {"status": "ok"}
    r = api.get("/ready")
    assert r.status_code == 200 and r.json()["ready"] is True


def test_ready_is_503_when_backend_is_down(settings):
    def boom(req):
        raise httpx.ConnectError("down")
    broken = httpx.Client(transport=httpx.MockTransport(boom), base_url="http://x")
    c = TestClient(create_app(Deps(broken, RuleBasedLLM(), settings)))
    assert c.get("/health").status_code == 200
    assert c.get("/ready").status_code == 503


def test_process_returns_decision_and_updates_metrics(api):
    d = api.post("/cases/A-001/process").json()
    assert d["route"] == "ready_for_account_creation"
    m = api.get("/metrics").json()
    assert m["case_volume"] == 1 and m["human_review_rate"] == 0.0 and m["cost_per_case"] > 0


def test_kill_switch_requires_the_right_token(api):
    assert api.post("/admin/kill-switch", json={"enabled": True}).status_code == 401
    assert api.post("/admin/kill-switch", json={"enabled": True}, headers={"X-Admin-Token": "nope"}).status_code == 401


def test_empty_configured_token_disables_the_endpoint(services, settings):
    settings.admin_token = ""
    c = TestClient(create_app(Deps(services, RuleBasedLLM(), settings)))
    assert c.post("/admin/kill-switch", json={"enabled": True}, headers={"X-Admin-Token": ""}).status_code == 401


def test_kill_switch_stops_the_pipeline_and_can_be_reversed(services, settings):
    class Counting(RuleBasedLLM):
        n = 0

        def chat(self, messages, tools=None):
            Counting.n += 1
            return super().chat(messages, tools)
    c = TestClient(create_app(Deps(services, Counting(), settings)))
    h = {"X-Admin-Token": "secret"}
    assert c.post("/admin/kill-switch", json={"enabled": True}, headers=h).json() == {"kill_switch": True}
    r = c.post("/cases/A-001/process")
    assert r.status_code == 503 and Counting.n == 0
    body = r.json()["detail"]
    assert body["fallback"] == "manual_process" and body["owner"] == settings.fallback_owner
    assert c.get("/ready").json()["kill_switch"] is True
    c.post("/admin/kill-switch", json={"enabled": False}, headers=h)
    assert c.post("/cases/A-001/process").status_code == 200


def test_override_flow(api):
    assert api.post("/cases/A-001/override", json={"route": "compliance_review", "by": "ops"}).status_code == 404
    api.post("/cases/A-001/process")
    assert api.post("/cases/A-001/override", json={"route": "approve", "by": "ops"}).status_code == 422
    r = api.post("/cases/A-001/override", json={"route": "compliance_review", "by": "ops"})
    assert r.status_code == 200 and r.json()["route"] == "compliance_review"
    assert api.get("/metrics").json()["override_rate"] == 1.0


def test_create_account_needs_processing_readiness_and_a_named_approver(api):
    assert api.post("/cases/A-001/create-account", json={"approved_by": "J"}).status_code == 404
    api.post("/cases/A-006/process")
    assert api.post("/cases/A-006/create-account", json={"approved_by": "J"}).status_code == 409
    api.post("/cases/A-001/process")
    assert api.post("/cases/A-001/create-account", json={"approved_by": ""}).status_code == 422


def test_create_account_is_safe_to_repeat(api, services):
    api.post("/cases/A-001/process")
    first = api.post("/cases/A-001/create-account", json={"approved_by": "J. Compliance"}).json()
    again = api.post("/cases/A-001/create-account", json={"approved_by": "J. Compliance"}).json()
    assert first["account_number"] == again["account_number"] and again["replayed"] is True
    assert services.get("/_admin/accounts").json()["count"] == 1


def test_create_account_core_bank_down_is_502_with_key(api, services, monkeypatch):
    monkeypatch.setattr("app.corebank.time.sleep", lambda s: None)
    api.post("/cases/A-001/process")
    services.post("/_admin/faults", json={"fail_before_commit": 99})
    r = api.post("/cases/A-001/create-account", json={"approved_by": "J"})
    assert r.status_code == 502 and r.json()["detail"]["idempotency_key"].startswith("acct-")


def test_metrics_empty_snapshot_is_all_zero():
    s = Metrics().snapshot()
    assert s["case_volume"] == 0 and s["cost_per_case"] == 0.0 and s["latency_p95_ms"] == 0.0


def test_metrics_rates_and_percentiles():
    m = Metrics()
    for i, route in enumerate(["ready_for_account_creation", "compliance_review", "ready_for_account_creation",
                               "manual_fallback"]):
        m.record_case(route, 0.1 * (i + 1), 1000, 500, fallback=(route == "manual_fallback"))
    m.record_override("A-1", "compliance_review", "ops")
    s = m.snapshot()
    assert s["case_volume"] == 4 and s["human_review_rate"] == 0.5 and s["override_rate"] == 0.25 and s["fallback_rate"] == 0.25
    assert s["latency_p50_ms"] == pytest.approx(200) and s["latency_p95_ms"] == pytest.approx(400)
    assert s["cost_per_case"] == pytest.approx((1000 * PRICE_IN_PER_M + 500 * PRICE_OUT_PER_M) / 1_000_000)
