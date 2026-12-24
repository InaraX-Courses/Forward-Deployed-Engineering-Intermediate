"""B5b - The HTTP service around the pipeline."""
import time

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from .corebank import CoreBankError, create_account
from .guard import ALLOWED_ROUTES
from .metrics import Metrics
from .pipeline import Deps, process_case


class OverrideBody(BaseModel):
    route: str
    by: str = Field(min_length=1)


class CreateAccountBody(BaseModel):
    approved_by: str = Field(min_length=1)


class KillSwitchBody(BaseModel):
    enabled: bool


def create_app(deps: Deps, metrics: Metrics = None):
    """Build the FastAPI app. Required endpoints:

    GET  /health                       -> {"status": "ok"} (never touches other systems)
    GET  /ready                        -> 200 {"ready": true, "kill_switch": bool} when GET /health on deps.services works,
                                          else 503 {"ready": false}
    POST /cases/{applicant_id}/process -> decision dict from process_case; record metrics (latency, tokens, route, fallback).
                                          When the kill switch is on: 503 {"detail": "agent_disabled", "fallback": "manual_process",
                                          "owner": settings.fallback_owner} and the pipeline must not run.
    POST /cases/{applicant_id}/override   body {route, by} -> 404 if the case was never processed, 422 if route is not in
                                          ALLOWED_ROUTES, else store the new route, record_override, return the decision.
    POST /cases/{applicant_id}/create-account  body {approved_by} -> 404 if never processed; 409 unless the stored route is
                                          ready_for_account_creation; else corebank.create_account with the case's
                                          company_name / registration_no. CoreBankError -> 502 {"detail", "idempotency_key"}.
    GET  /metrics                      -> Metrics.snapshot()
    POST /admin/kill-switch            body {enabled}; header X-Admin-Token must equal settings.admin_token, and an empty
                                          configured token disables the endpoint (401 always).
    """
    # TODO B5: build every endpoint above
    raise NotImplementedError
