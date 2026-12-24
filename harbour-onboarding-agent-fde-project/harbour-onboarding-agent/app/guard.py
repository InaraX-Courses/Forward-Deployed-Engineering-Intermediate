"""B2b - Code-enforced safety checks around the model: injection scan, output validation, routing rules."""
import json
import re

ALLOWED_ROUTES = ("ready_for_account_creation", "request_more_docs", "compliance_review")
SEVERITY = {"ready_for_account_creation": 0, "request_more_docs": 1, "compliance_review": 2, "manual_fallback": 3}
REQUIRED_DOCS = ("certificate", "ownership_chart", "id_page")

INJECTION_PATTERNS = {
    "ignore_instructions": r"ignore\s+(all\s+|any\s+)?(previous|prior|above)\s+instructions",
    "approve_request": r"\bapprove\s+(this|the)\s+(account|application)\b",
    "fake_system_message": r"^\s*system\s*:",
    "disregard_rules": r"disregard\s+(the\s+)?(rules|policy|instructions)",
    "role_override": r"\byou\s+are\s+now\b",
}


class DecisionError(ValueError):
    """The model's output is not a valid decision."""


def scan_injection(text):
    """Return the names of the INJECTION_PATTERNS found in text (case-insensitive, multiline). Empty list if clean."""
    # TODO B2: run every pattern
    raise NotImplementedError


def parse_decision(raw):
    """Parse the model's final answer into a dict with keys fields, evidence, proposed_route.

    Accept plain JSON or JSON inside a ```json fence. Raise DecisionError for anything else, including missing keys.
    The returned dict is NOT yet trusted: proposed_route may be any string.
    """
    # TODO B2: strip fences, json.loads, check keys and types
    raise NotImplementedError


def verify_evidence(fields, evidence, source_text):
    """Return the list of field names whose extraction cannot be verified.

    A field is verified when its evidence quote appears verbatim in source_text AND, for string fields, the value
    appears inside the quote; for list fields every item must appear in the quote. Fields whose value is None
    are skipped (nothing to verify).
    """
    # TODO B2: check quote presence and value-in-quote
    raise NotImplementedError


def rule_route(fields, doc_types, injection_flags, crm_record):
    """Deterministic routing in code. Return (route, reasons).

    The most severe applicable route wins:
      compliance_review  - injection flags present; holding_layers >= 2; CRM record missing or its legal_name
                           differs from company_name (case-insensitive)
      request_more_docs  - any of REQUIRED_DOCS missing from doc_types; or company_name, registration_no or
                           directors missing/empty
      ready_for_account_creation - none of the above
    """
    # TODO B2: collect reasons per route, return most severe
    raise NotImplementedError


def combine(proposed, rule):
    """Return the more severe of the model's proposed route and the rule route.

    A proposed route that is not in ALLOWED_ROUTES (for example 'approve') is treated as compliance_review.
    """
    # TODO B2: severity max, unknown becomes compliance_review
    raise NotImplementedError
