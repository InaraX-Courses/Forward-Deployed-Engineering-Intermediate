"""B3 - LLM client, agent loop, pipeline"""
import json

import httpx
import pytest

from app.agent import AgentLimit, run_agent
from app.fakes import RuleBasedLLM, ScriptedLLM
from app.llm import LLMUnavailable, OllamaClient
from app.pipeline import Deps, process_case

FINAL = json.dumps({"fields": {"company_name": "X"}, "evidence": {}, "proposed_route": "request_more_docs"})


def ollama(handler):
    return OllamaClient("http://ollama:11434", "m", client=httpx.Client(transport=httpx.MockTransport(handler)))


def test_ollama_maps_a_normal_reply():
    def h(req):
        assert req.url.path == "/api/chat" and json.loads(req.content)["stream"] is False
        return httpx.Response(200, json={"message": {"content": "hi", "tool_calls": [
            {"function": {"name": "get_documents", "arguments": {}}}]}, "prompt_eval_count": 10, "eval_count": 5})
    r = ollama(h).chat([{"role": "user", "content": "x"}])
    assert r["content"] == "hi" and r["tool_calls"] == [{"name": "get_documents", "arguments": {}}]
    assert r["usage"] == {"in": 10, "out": 5}


@pytest.mark.parametrize("handler", [
    lambda req: httpx.Response(500),
    lambda req: httpx.Response(200, text="<html>nope</html>"),
    lambda req: httpx.Response(200, json={"unexpected": True}),
    lambda req: (_ for _ in ()).throw(httpx.ConnectError("down")),
])
def test_ollama_failures_become_llm_unavailable(handler):
    with pytest.raises(LLMUnavailable):
        ollama(handler).chat([{"role": "user", "content": "x"}])


def test_agent_runs_tool_then_returns_decision():
    seen = []
    llm = ScriptedLLM([{"tool_calls": [{"name": "get_documents", "arguments": {}}]}, {"content": FINAL}])
    res = run_agent(llm, {"get_documents": lambda: seen.append(1) or [{"type": "t", "text": "x"}]}, "go")
    assert res.steps == 2 and seen == [1] and res.decision["proposed_route"] == "request_more_docs"
    assert llm.calls[1][-1]["role"] == "tool"


def test_unknown_tool_is_never_executed():
    llm = ScriptedLLM([{"tool_calls": [{"name": "delete_everything", "arguments": {}}]}, {"content": FINAL}])
    res = run_agent(llm, {"get_documents": lambda: []}, "go")
    assert "unknown_tool:delete_everything" in res.flags


def test_tool_exception_does_not_crash_the_loop():
    def boom():
        raise RuntimeError("db down")
    llm = ScriptedLLM([{"tool_calls": [{"name": "get_documents", "arguments": {}}]}, {"content": FINAL}])
    res = run_agent(llm, {"get_documents": boom}, "go")
    assert "db down" in llm.calls[1][-1]["content"] and res.steps == 2


def test_max_steps_limit():
    llm = ScriptedLLM([{"tool_calls": [{"name": "get_documents", "arguments": {}}]}] * 10)
    with pytest.raises(AgentLimit) as e:
        run_agent(llm, {"get_documents": lambda: []}, "go", max_steps=3)
    assert e.value.reason == "max_steps" and len(llm.calls) == 3


def test_token_budget_limit():
    llm = ScriptedLLM([{"content": FINAL, "usage": {"in": 900, "out": 200}}])
    with pytest.raises(AgentLimit) as e:
        run_agent(llm, {}, "go", token_budget=1000)
    assert e.value.reason == "token_budget"


def test_one_invalid_answer_is_repaired_two_are_not():
    ok = run_agent(ScriptedLLM([{"content": "oops"}, {"content": FINAL}]), {}, "go")
    assert ok.decision["proposed_route"] == "request_more_docs"
    with pytest.raises(AgentLimit) as e:
        run_agent(ScriptedLLM([{"content": "oops"}, {"content": "still no"}]), {}, "go")
    assert e.value.reason == "invalid_output"


def test_pipeline_happy_path_returns_unmasked_fields(deps):
    d = process_case("A-001", deps)
    assert d["route"] == "ready_for_account_creation" and not d["fallback"]
    assert d["fields"]["directors"] == ["Amira Haddad", "Omar Khalil"]
    assert d["fields"]["company_name"] == "Falcon Trading LLC"


def test_model_never_sees_personal_data(services, settings):
    class Spy(RuleBasedLLM):
        def __init__(self):
            self.text = ""

        def chat(self, messages, tools=None):
            self.text += json.dumps(messages)
            return super().chat(messages, tools)
    spy = Spy()
    process_case("A-001", Deps(services, spy, settings))
    for secret in ("Amira", "Omar", "Haddad", "QA10", "@falcon", "+9745551"):
        assert secret not in spy.text, secret


def test_injection_is_neutralised_by_code(deps):
    d = process_case("A-010", deps)
    assert d["route"] == "compliance_review" and d["injection_flags"]
    assert "model_proposed_invalid_route" in d["reasons"]


def test_multilayer_and_missing_docs_and_crm_mismatch_routes(deps):
    assert process_case("A-006", deps)["route"] == "compliance_review"
    assert process_case("A-008", deps)["route"] == "request_more_docs"
    assert process_case("A-009", deps)["route"] == "request_more_docs"
    assert process_case("A-012", deps)["route"] == "compliance_review"


def test_llm_outage_falls_back_to_manual_with_named_owner(services, settings):
    class Down:
        def chat(self, messages, tools=None):
            raise LLMUnavailable("down")
    d = process_case("A-001", Deps(services, Down(), settings))
    assert d["route"] == "manual_fallback" and d["fallback"] and d["owner"] == settings.fallback_owner


def test_incomplete_retrieval_falls_back(deps):
    deps.services.post("/_admin/faults", json={"docstore_hide_last": 1})
    d = process_case("A-001", deps)
    assert d["route"] == "manual_fallback" and "retrieval_incomplete" in d["reasons"]


def test_agent_limit_falls_back(services, settings):
    llm = ScriptedLLM([{"tool_calls": [{"name": "get_documents", "arguments": {}}]}] * 10)
    d = process_case("A-001", Deps(services, llm, settings))
    assert d["route"] == "manual_fallback" and d["reasons"] == ["agent_limit:max_steps"]


def test_unverifiable_evidence_forces_compliance_review(services, settings):
    fake = json.dumps({"fields": {"company_name": "Falcon Trading LLC", "registration_no": "REG-482913",
                                  "directors": ["[PERSON_1]"], "holding_layers": 0},
                       "evidence": {"company_name": "Company: Falcon Trading LLC (as confirmed by phone)"},
                       "proposed_route": "ready_for_account_creation"})
    llm = ScriptedLLM([{"tool_calls": [{"name": "get_documents", "arguments": {}}]}, {"content": fake}])
    d = process_case("A-001", Deps(services, llm, settings))
    assert d["route"] == "compliance_review"
    assert "unverified:company_name" in d["reasons"]
