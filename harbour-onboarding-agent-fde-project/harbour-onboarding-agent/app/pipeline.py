"""B3c - The full case pipeline: retrieve, mask, run the agent, verify, route in code, fall back safely."""
import json
from dataclasses import dataclass
from typing import Any

from .agent import AgentLimit, run_agent
from .docstore import IncompleteRetrieval, fetch_all_documents
from .guard import combine, rule_route, scan_injection, verify_evidence
from .llm import LLMUnavailable
from .masking import Masker, find_person_names


@dataclass
class Deps:
    services: Any      # httpx.Client pointed at the bank back-end
    llm: Any           # object with chat(messages, tools)
    settings: Any


def _fallback(applicant_id, reason, deps):
    return {"applicant_id": applicant_id, "route": "manual_fallback", "reasons": [reason], "fields": {},
            "injection_flags": [], "steps": 0, "tokens_in": 0, "tokens_out": 0, "fallback": True,
            "owner": deps.settings.fallback_owner}


def process_case(applicant_id, deps):
    """Return a decision dict:
    {"applicant_id", "route", "reasons", "fields", "injection_flags", "steps", "tokens_in", "tokens_out", "fallback", "owner"}

    1. fetch_all_documents; on IncompleteRetrieval (or HTTP error) return _fallback(applicant_id, "retrieval_incomplete", deps).
    2. Mask names/passports/emails/phones; the model only ever sees masked text. Tools: get_documents returns
       [{"type","text"}] with masked text; get_crm_record(registration_no) returns the CRM JSON (or {"error": "not found"}).
    3. run_agent(...) with deps.settings.max_steps / token_budget. On LLMUnavailable return _fallback(..., "llm_unavailable");
       on AgentLimit return _fallback(..., "agent_limit:" + reason).
    4. injection_flags = scan_injection over the RAW document text. bad = verify_evidence(fields, evidence, masked text);
       unverified fields add reason "unverified:<field>" and force compliance_review.
    5. fields = masker.unmask(model fields). Look up the CRM yourself in code (registration_no from the fields), then
       rule_route(...) and combine(proposed_route, rule). Add "model_proposed_invalid_route" to reasons when the model
       proposed a route outside ALLOWED_ROUTES.
    """
    # TODO B3: orchestrate the steps above
    raise NotImplementedError
