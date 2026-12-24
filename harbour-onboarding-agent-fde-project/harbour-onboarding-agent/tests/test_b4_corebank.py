"""B4 - reliable write-back"""
import httpx
import pytest

from app.corebank import CoreBankError, create_account, idempotency_key


def mock_client(handler):
    return httpx.Client(transport=httpx.MockTransport(handler), base_url="http://core")


def args():
    return ("A-001", "Falcon Trading LLC", "REG-482913", "J. Compliance")


def test_idempotency_key_is_stable_and_distinct():
    k = idempotency_key("A-001")
    assert k == idempotency_key("A-001") and k != idempotency_key("A-002")
    assert k.startswith("acct-") and len(k) == 5 + 24


def test_success_first_try(services):
    r = create_account(services, *args(), sleep=lambda s: None)
    assert r["account_number"] == "ACC-000001" and r["replayed"] is False


def test_timeout_after_commit_does_not_create_duplicates(services):
    services.post("/_admin/faults", json={"timeout_after_commit": 2})
    r = create_account(services, *args(), sleep=lambda s: None)
    assert r["replayed"] is True
    assert services.get("/_admin/accounts").json()["count"] == 1


def test_gateway_down_then_recovers(services):
    services.post("/_admin/faults", json={"fail_before_commit": 1})
    r = create_account(services, *args(), sleep=lambda s: None)
    assert r["account_number"] == "ACC-000001"
    assert services.get("/_admin/accounts").json()["count"] == 1


def test_client_errors_are_not_retried():
    calls = []

    def h(req):
        calls.append(1)
        return httpx.Response(400, text="missing legal_name")
    with pytest.raises(CoreBankError) as e:
        create_account(mock_client(h), *args(), sleep=lambda s: None)
    assert e.value.status == 400 and len(calls) == 1


def test_all_attempts_use_the_same_key_and_backoff_doubles():
    keys, sleeps = [], []

    def h(req):
        keys.append(req.headers["Idempotency-Key"])
        return httpx.Response(503)
    with pytest.raises(CoreBankError) as e:
        create_account(mock_client(h), *args(), max_retries=3, backoff=0.1, sleep=sleeps.append)
    assert len(keys) == 4 and len(set(keys)) == 1 and keys[0] == idempotency_key("A-001")
    assert sleeps == pytest.approx([0.1, 0.2, 0.4])
    assert e.value.idempotency_key == keys[0] and e.value.status == 503


def test_transport_errors_are_retried():
    n = {"i": 0}

    def h(req):
        n["i"] += 1
        if n["i"] == 1:
            raise httpx.ConnectError("reset")
        return httpx.Response(201, json={"account_number": "ACC-9", "replayed": False})
    assert create_account(mock_client(h), *args(), sleep=lambda s: None)["account_number"] == "ACC-9"
