"""B7 - container, deployment config, smoke test, runbook"""
import re
from pathlib import Path

import httpx
import pytest
import yaml
from fastapi.testclient import TestClient

from scripts.smoke_test import run_smoke

ROOT = Path(__file__).parents[1]


def read(p):
    f = ROOT / p
    assert f.exists(), f"{p} is missing"
    return f.read_text()


def load_yaml(p):
    data = yaml.safe_load(read(p))
    assert isinstance(data, dict), f"{p} is not valid YAML configuration"
    return data


def test_dockerfile_is_production_shaped():
    d = read("Dockerfile")
    assert re.search(r"^FROM python:3\.\d+-slim", d, re.M)
    users = re.findall(r"^USER (\S+)", d, re.M)
    assert users and users[-1] not in ("root", "0")
    assert "HEALTHCHECK" in d and re.search(r"EXPOSE 8000", d) and "uvicorn" in d
    assert "requirements.txt" in d.split("COPY app")[0], "install dependencies before copying code (layer caching)"
    assert not re.search(r"ADMIN_TOKEN\s*=|sk-[A-Za-z0-9]{10,}", d)


def test_compose_defines_the_full_stack():
    c = load_yaml("docker-compose.yml")
    s = c["services"]
    assert {"ollama", "mock", "agent"} <= set(s)
    dep = s["agent"]["depends_on"]
    assert "mock" in dep
    assert "healthcheck" in s["mock"]


def test_compose_takes_secrets_from_the_environment():
    env = load_yaml("docker-compose.yml")["services"]["agent"]["environment"]
    env = env if isinstance(env, dict) else dict(e.split("=", 1) for e in env)
    assert str(env["ADMIN_TOKEN"]).startswith("${")
    assert env["SERVICES_URL"].startswith("http://mock")


def test_render_blueprint():
    r = load_yaml("render.yaml")
    svcs = r["services"]
    assert len(svcs) >= 2 and all(s.get("healthCheckPath") == "/health" for s in svcs)
    agent = next(s for s in svcs if "agent" in s["name"])
    tok = next(e for e in agent["envVars"] if e["key"] == "ADMIN_TOKEN")
    assert "value" not in tok and (tok.get("generateValue") or tok.get("sync") is False)


def test_ci_pipeline_gates_the_image_on_tests_and_eval():
    ci = load_yaml(".github/workflows/ci.yml")
    triggers = ci.get("on") or ci.get(True)
    assert "push" in triggers and "pull_request" in triggers
    jobs = ci["jobs"]
    steps = lambda j: " ".join(str(s.get("run", "")) for s in jobs[j]["steps"])
    assert "pytest" in steps("test") and "evals.run_eval" in steps("test")
    assert "docker build" in steps("image")
    need = jobs["image"]["needs"]
    assert "test" in (need if isinstance(need, list) else [need])


def test_smoke_passes_on_a_healthy_service(api):
    res = run_smoke(api, admin_token="secret")
    assert {n for n, _, _ in res} == {"health", "ready", "clean_case", "injection", "metrics", "kill_switch"}
    assert all(ok for _, ok, _ in res), res


def test_smoke_skips_kill_switch_without_token(api):
    assert "kill_switch" not in {n for n, _, _ in run_smoke(api)}


def test_smoke_reports_failures_instead_of_crashing():
    broken = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(500, text="boom")), base_url="http://x")
    res = run_smoke(broken, admin_token="secret")
    assert len(res) == 6 and not any(ok for _, ok, _ in res)


def test_smoke_detects_a_dead_kill_switch(deps):
    from app.api import create_app
    deps.settings.admin_token = "secret"
    c = TestClient(create_app(deps))
    res = dict((n, ok) for n, ok, _ in run_smoke(c, admin_token="wrong-token"))
    assert res["kill_switch"] is False


RUNBOOK_SECTIONS = ["Start and stop", "Health checks", "Kill switch", "Failure modes", "Metrics to watch", "Rollback", "Contacts"]


def test_runbook_has_every_section_with_content():
    text = read("docs/RUNBOOK.md")
    for title in RUNBOOK_SECTIONS:
        m = re.search(rf"^## {re.escape(title)}\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        assert m, f"missing section: {title}"
        assert len([l for l in m.group(1).splitlines() if l.strip()]) >= 2, f"section too thin: {title}"


def test_runbook_covers_the_real_failure_modes():
    text = read("docs/RUNBOOK.md").lower()
    for term in ("manual_fallback", "/admin/kill-switch", "idempotency", "incomplete", "ollama", "compliance"):
        assert term in text, f"runbook never mentions {term}"
